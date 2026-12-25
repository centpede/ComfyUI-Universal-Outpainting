"""CPU-only registration check. Run in a fresh process with trusted local code."""
import argparse
import asyncio
from pathlib import Path
import sys


def load(path, nodes):
    """Read back the classes loaded by the real ComfyUI loader."""
    previous = dict(nodes.NODE_CLASS_MAPPINGS)
    if not asyncio.run(nodes.load_custom_node(str(path))):
        raise RuntimeError(f"ComfyUI could not load {path.name}")
    for key, original in previous.items():
        if nodes.NODE_CLASS_MAPPINGS.get(key) is not original:
            raise AssertionError(f"Overlapping registration for {key}")
    return {key: cls for key, cls in nodes.NODE_CLASS_MAPPINGS.items() if key not in previous}


def custom_types(classes):
    return {kind for cls in classes.values() for kind in cls.RETURN_TYPES
            if kind not in {"IMAGE", "MASK", "LATENT", "STRING"}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", type=Path, help="ComfyUI root")
    parser.add_argument("--peer", type=Path, help="Optional trusted extension for a coexistence test")
    args = parser.parse_args()
    sys.argv = ["main.py", "--cpu"]
    sys.path.insert(0, str(args.host.resolve()))
    import comfy.options
    comfy.options.enable_args_parsing()
    import nodes

    peer = load(args.peer.resolve(), nodes) if args.peer else {}
    project = load(Path(__file__).resolve().parents[1], nodes)
    assert len(project) == 6
    assert all(key.startswith("UniversalOutpaint") for key in project)
    assert not custom_types(peer).intersection(custom_types(project))
    assert all(nodes.NODE_CLASS_MAPPINGS[key] is cls for key, cls in peer.items())
    print(f"Registered {len(project)} project nodes alongside {len(peer)} peer nodes.")


if __name__ == "__main__":
    main()
