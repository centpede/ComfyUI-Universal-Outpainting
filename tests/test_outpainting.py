"""CPU contract tests with synthetic data and a minimal host sampler."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
from types import ModuleType
import unittest
from unittest.mock import Mock, patch

import numpy as np
from PIL import Image
import torch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("public_outpainting", ROOT / "__init__.py")
package = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = package


class Sampler:
    def sample(self, **kwargs):
        return (kwargs["latent_image"],)


stub = ModuleType("nodes")
stub.KSampler = Sampler
with patch.dict(sys.modules, nodes=stub):
    SPEC.loader.exec_module(package)
    from public_outpainting.core import analysis, geometry, masking, ollama, diagnostics

NODES = package.NODE_CLASS_MAPPINGS
SIZES = [(640, 640), (800, 600), (900, 600), (540, 960), (1280, 720), (1260, 540),
         (704, 1616), (704, 824), (538, 658), (1366, 768), (3840, 2160)]


def node(name):
    return NODES["UniversalOutpaint" + name]()


def plan(width=320, height=320, mode="Original", space=0, model="No Vision"):
    image = torch.full((1, height, width, 3), 0.32)
    return node("Analysis").run(image, model, "Detect", space, 1.0, "", "Automatic", mode)


class Contract(unittest.TestCase):
    def test_registration(self):
        self.assertEqual(len(NODES), 6)
        self.assertEqual(len(set(NODES.values())), 6)
        self.assertEqual(set(NODES), set(package.NODE_DISPLAY_NAME_MAPPINGS))
        for key, cls in NODES.items():
            self.assertTrue(key.startswith("UniversalOutpaint"))
            self.assertEqual(cls.CATEGORY, "Universal Outpainting")
            self.assertTrue(callable(getattr(cls, cls.FUNCTION)))

    def test_graph(self):
        data = json.loads(next((ROOT / "workflows").glob("*.json")).read_text(encoding="utf8"))
        nodes = {n["id"]: n for n in data["nodes"]}
        self.assertEqual(len(nodes), len(data["nodes"]))
        self.assertEqual(set(NODES), {n["type"] for n in nodes.values() if n["type"] in NODES})
        links = {link[0]: link for link in data["links"]}
        self.assertEqual(len(links), len(data["links"]))
        for key, src, port, dst, slot, kind in links.values():
            output = nodes[src]["outputs"][port]
            target = nodes[dst]["inputs"][slot]
            self.assertEqual(kind, output["type"])
            self.assertEqual(kind, target["type"])
            self.assertIn(key, output["links"])
            self.assertEqual(key, target["link"])
        for i, n in nodes.items():
            cls = NODES.get(n["type"])
            for slot, inp in enumerate(n.get("inputs", [])):
                if inp["link"] is None:
                    self.assertEqual((n["type"], inp["name"]), ("ZImageFunControlnet", "image"))
                    continue
                self.assertEqual(links[inp["link"]][3:5], [i, slot])
                if cls and cls is not type(node("Sampler")):
                    self.assertEqual(cls.INPUT_TYPES()["required"][inp["name"]][0], inp["type"])
            for port, out in enumerate(n.get("outputs", [])):
                if cls:
                    self.assertEqual(cls.RETURN_TYPES[port], out["type"])
                for key in out["links"] or []:
                    self.assertEqual(links[key][1:3], [i, port])
        visited = set()
        def visit(i, path):
            self.assertNotIn(i, path)
            if i in visited:
                return
            for inp in nodes[i]["inputs"]:
                if inp["link"] is not None:
                    visit(links[inp["link"]][1], path | {i})
            visited.add(i)
        for i in (90, 42):
            visit(i, set())
        self.assertEqual(visited, set(nodes))
        self.assertFalse(nodes[1]["widgets_values"][0])
        self.assertEqual([nodes[i]["widgets_values"][:2] for i in (16, 26, 36)],
                         [[537155, "fixed"], [882572, "fixed"], [340267, "fixed"]])

    def test_sampler(self):
        value, timing = node("Sampler").timed(latent_image="latent")
        self.assertEqual(value, "latent")
        self.assertGreaterEqual(timing[1], 0)

    def test_shapes(self):
        for w, h in SIZES:
            with self.subTest(size=(w, h)):
                rect = geometry.fit(w, h, [0]*4, [], 0)
                x, y, right, bottom = rect
                self.assertTrue(0 <= x < right <= 1920 and 0 <= y < bottom <= 1080)
                self.assertLessEqual(abs((right-x)*h - (bottom-y)*w), max(w, h))
                self.assertIn(True, [right-x == 1920, bottom-y == 1080])
                self.assertTrue(all(d % 16 == 0 for d in geometry.dim(geometry.near(rect, []))))

    def test_reserve(self):
        with patch.object(analysis, "describe", return_value=("portrait", "wall", [50, 0, 850, 999], [3], "knee")):
            p = plan(mode="Automatic", model="qwen3.5:4b")[0]
            self.assertEqual(p["r"][3], 1080-round(1080*.27))
        self.assertEqual(plan(mode="Full Body")[0]["r"][3], 540)
        self.assertEqual(plan(mode="Manual", space=70)[0]["r"][3], 324)
        self.assertEqual(geometry.edge_hits([0, 300, 600, 850], [], 400, 400, 0), [0])
        with patch.object(analysis, "describe", return_value=("portrait", "wall", [50, 0, 850, 999], [3])):
            self.assertEqual(plan(space=60, model="qwen3.5:9b")[0]["r"][3], 810)

    def test_lazy_and_tolerance(self):
        finish = node("Composite")
        with patch.object(analysis, "describe", side_effect=AssertionError):
            for w, h in [(320, 180), (1366, 768)]:
                p = plan(w, h, model="qwen3.5:4b")[0]
                self.assertEqual(finish.check_lazy_status(p), [])
                self.assertEqual(tuple(finish.run(p)[0].shape), (1, 1080, 1920, 3))
        self.assertEqual(finish.check_lazy_status({"skip": False}), ["joined"])
        self.assertEqual(finish.check_lazy_status({"skip": False}, {"skip": True}), [])
        self.assertEqual(node("SeamCorrection").check_lazy_status({"n": geometry.FULL}), [])

    def test_original_protection(self):
        p, first, hard, _ = plan()
        self.assertEqual(hard[0, 0, 0], 1)
        self.assertEqual(hard[0, hard.shape[1]//2, hard.shape[2]//2], 0)
        wide, outer, _, _ = node("Environment").run(p, torch.ones_like(first), None)
        joined, fixed, _, _ = node("SeamCorrection").run(wide, torch.ones_like(outer))
        final, _ = node("Composite").run(p, joined, torch.zeros_like(fixed))
        keep = p["keep"] == 1
        np.testing.assert_array_equal(final[0].numpy()[keep], p["base"][keep])
        self.assertTrue(np.any((p["keep"] > 0) & (p["keep"] < 1)))

    def test_defects(self):
        a = np.full((256, 256, 3), 125, np.uint8)
        self.assertFalse(masking.corners(Image.fromarray(a)))
        a[:48, :32] = 255
        self.assertEqual(masking.corners(Image.fromarray(a)), [(0, 0, 32, 48)])
        a[:] = 125
        a[32:35] += 5
        a[:, 220:223] += 5
        self.assertEqual({axis for axis, _ in masking.seams(Image.fromarray(a))}, {0, 1})

    def test_reject_bad_inputs(self):
        with self.assertRaises(ValueError):
            plan(7, 20)
        with self.assertRaises(ValueError):
            plan(space=71)
        with self.assertRaises(ValueError):
            plan(model="unrecognized")

    def test_reports(self):
        info = dict(info=["Test"], timings={"Pass": ("old", 1.0)}, prompts=["synthetic"], masks=[])
        with tempfile.TemporaryDirectory() as tmp, patch.object(diagnostics, "context", return_value="new"):
            with patch.dict(sys.modules, folder_paths=Mock(get_output_directory=lambda: tmp)):
                node("Diagnostics").run(info)
                self.assertEqual(list(Path(tmp).iterdir()), [])
                node("Diagnostics").run(info, True)
                text = next(Path(tmp).rglob("*.txt")).read_text(encoding="utf8")
                self.assertIn("Cached", text)
                self.assertIn("synthetic", text)


class Vision(unittest.TestCase):
    valid = dict(scene="landscape", background="grass", cut=[], box=[0]*4)

    def test_validation(self):
        self.assertEqual(ollama.validate(self.valid)[2], [0]*4)
        for change in [dict(box=[0, 1]), dict(box=[False]*4), dict(box=[500, 2, 100, 400]),
                       dict(cut="top"), dict(cut=["east"]), dict(scene=1), dict(background=" "), dict(extra=1)]:
            with self.assertRaises(ValueError):
                ollama.validate({**self.valid, **change})
        with self.assertRaises(ValueError):
            ollama.validate(dict(self.valid, crop_level="invalid"), True)

    @patch.object(ollama.http.client, "HTTPConnection")
    def test_local_only(self, connect):
        connection = connect.return_value
        response = connection.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps({"message": {"content": json.dumps(self.valid)}}).encode()
        image = Image.new("RGB", (20, 20))
        ollama.describe(image, "qwen3.5:4b")
        connect.assert_called_once_with("127.0.0.1", 11434, timeout=240)
        self.assertEqual(json.loads(connection.request.call_args.args[2])["keep_alive"], 0)
        connection.close.assert_called_once()
        response.read.return_value = b"invalid"
        with self.assertRaisesRegex(RuntimeError, "Invalid"):
            ollama.describe(image, "qwen3.5:4b")
        response.status = 404
        with self.assertRaisesRegex(RuntimeError, "404"):
            ollama.describe(image, "qwen3.5:4b")
        connection.request.side_effect = ConnectionRefusedError
        with self.assertRaisesRegex(RuntimeError, "No Vision"):
            ollama.describe(image, "qwen3.5:9b")
        connect.reset_mock()
        plan()
        connect.assert_not_called()
