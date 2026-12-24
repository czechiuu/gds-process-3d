"""Run the synthetic demo locally. Requires KLayout and, for rendering, Blender."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
from check_environment import discover


def overview(folder, states):
    # Relative references let the SVG stay editable and the renders stay separate.
    elements = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'width="1600" height="424" viewBox="0 0 1600 424">',
        '<rect width="1600" height="424" fill="#f5f7f7"/>',
        '<g font-family="Arial, Helvetica, sans-serif" fill="#142f35">',
    ]
    for i, state in enumerate(states, 1):
        x = 200 + 400 * (i - 1)
        elements += [
            f'<g id="step-{i:02d}">',
            f'<ellipse cx="{x}" cy="239" rx="115" ry="21" fill="#243f47" opacity=".09"/>',
            f'<image x="{x-180}" y="22" width="360" height="280" xlink:href="step-{i:02d}.png"/>',
            f'<text x="{x}" y="340" text-anchor="middle" font-size="28" font-weight="bold">'
            f'{escape(state["title"])}</text>',
            f'<text x="{x}" y="379" text-anchor="middle" fill="#48676c" font-size="17" '
            f'letter-spacing="2">{i:02d}  /  {escape(state["phase"].upper())}</text>',
            '</g>',
        ]
        if i < len(states):
            elements.append(f'<path d="M{x+176} 165h48m-13-12 13 12-13 12" stroke="#658287" '
                            'fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    elements.append("</g></svg>")
    with (folder / "overview.svg").open("x", encoding="utf-8") as out:
        out.write("\n".join(elements) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="A new directory")
    parser.add_argument("--no-render", action="store_true", help="Stop after GDS audit and state validation")
    args = parser.parse_args()
    tools = discover()
    for tool in (["klayout"] if args.no_render else ["klayout", "blender"]):
        if not tools[tool]:
            parser.error(f"Cannot find {tool}. Set {tool.upper()}_BIN to the executable.")
    folder = args.output.resolve()
    if folder.exists():
        parser.error("Choose a new output directory. Existing data will not be overwritten.")
    folder.mkdir(parents=True)
    subprocess.run([tools["klayout"], "-b", "-r", str(HERE / "make_demo.py"),
                    "-rd", "demo_dir=" + str(folder)], check=True)
    subprocess.run([sys.executable, "-B", str(SCRIPTS / "validate_process.py"),
                    str(folder / "process_plan.json"), "--output", str(folder / "process_states.json")],
                   check=True)
    states = json.loads((folder / "process_states.json").read_text(encoding="utf-8"))["states"]
    if [s["present"] for s in states] != [
        ["base", "marker"], ["base", "marker", "frame"],
        ["base", "marker", "frame", "guide"], ["base", "frame", "guide"],
    ]:
        raise ValueError("Unexpected fixture states")
    if not args.no_render:
        subprocess.run([tools["blender"], "--background", "--factory-startup", "--disable-autoexec",
                        "--python-exit-code", "1", "--python", str(HERE / "render_demo.py"),
                        "--", str(folder)], check=True)
        for name in ["fixture.blend", *(f"step-{i:02d}.png" for i in range(1, 5))]:
            if not (folder / name).stat().st_size:
                raise ValueError("Empty output: " + name)
        overview(folder, states)
    print("Demo results:", folder)


if __name__ == "__main__":
    main()
