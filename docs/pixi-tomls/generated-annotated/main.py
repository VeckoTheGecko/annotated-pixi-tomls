from pathlib import Path
from tempfile import TemporaryDirectory
import textwrap
from typing import Protocol
from typing import Self
import sys
import os
import subprocess
import difflib
import whatthepatch

SCRIPT_FOLDER = Path(__file__).parent
DIFFER = difflib.Differ()

ALLOWED_PIXI_SUBCOMMANDS: list[tuple[str, str]] = [
    # i.e., subcommands that manipulate the Pixi toml
    ("pixi", "workspace"),
    ("pixi", "add"),
]
DEFAULT_TEMPLATE = """**Command**<br>
`{cmd}`<br>
**Result**<br>
```diff
{patch}
```
"""

TomlPatch = str  # unified diff as provided by difflib.unified_diff
Command = list[str]
Template = str
Annotation = tuple[Command, TomlPatch, Template]


def diff(before: str, after: str):
    "Compare two texts and return a diff. The texts are (multiline) strings."
    return "\n".join(difflib.unified_diff(before.splitlines(), after.splitlines()))


def apply_patch(content: str, patch: str) -> str:
    """Apply a unified diff patch (as produced by diff()) to content."""
    if not patch.strip():
        return content
    [parsed] = whatthepatch.parse_patch(patch)
    return "\n".join(whatthepatch.apply_diff(parsed, content))


def render_annotation(annotation: Annotation) -> str:
    return annotation[2].format(
        cmd=" ".join(
            annotation[0]
        ),  # TODO(2) make sure that this renders/escapes properly
        patch=annotation[1],
    )


def render_annotations(annotations: list[Annotation]) -> str:
    parts = []
    for number, annotation in enumerate(annotations, start=1):
        s = render_annotation(annotation).splitlines()
        part = f"{number}. {s[0]}\n"
        part += textwrap.indent("\n".join(s[1:]) + "\n", 3 * " ")
        parts.append(part)
    return "\n".join(parts)


def render_toml_in_md(toml_patches: list[TomlPatch]) -> str:
    content = ""
    for patch in toml_patches:
        content = apply_patch(content, patch)
    ret = "```toml\n"
    ret += content
    if content and not content.endswith("\n"):
        ret += "\n"
    ret += "```"
    return ret


def render_md(pairs_raw: list[tuple[Annotation | None, TomlPatch]]) -> str:
    # populate the patches with annotation markers
    pairs: list[tuple[Annotation | None, TomlPatch]] = []
    annotation_number = 1
    for annotation, patch in pairs_raw:
        if annotation is None:
            pairs.append((annotation, patch))
            continue
        pairs.append((annotation, insert_annotation_number(patch, annotation_number)))
        annotation_number += 1

    annotations = [pair[0] for pair in pairs if pair[0] is not None]
    patches = [pair[1] for pair in pairs]
    ret = render_toml_in_md(patches)
    ret += "\n\n"
    return ret + render_annotations(annotations)


def insert_annotation_number(patch: TomlPatch, number: int) -> TomlPatch:
    """
    Inserts annotation number on the first changed line

    Diff of
    ```
    # Something else
    +[workspace]
    +channels = ["https://prefix.dev/conda-forge"]
    ```
    with number=1, becomes
    ```
    # Something else
    +[workspace] # (1)!
    +channels = ["https://prefix.dev/conda-forge"]
    ```
    """
    lines = patch.splitlines()
    for i in range(len(lines)):
        if lines[i].startswith("+"):
            lines[i] += f" # ({number})!"
            return "\n".join(lines)
    raise ValueError(
        "None of the lines in the patch started with a '+'. Is this an actual patch?"
    )


class TomlModification(Protocol):
    def get_annotation_and_patch(
        self,
        cwd: Path,  # temporary Pixi workspace path (to run Pixi commands)
    ) -> tuple[
        Annotation | None,  # adding an annotation is optional
        TomlPatch,  # patch is required
    ]: ...


class TomlInit(Protocol):
    def get_toml_content(
        self,
    ) -> str: ...


class PixiToml(TomlInit):
    def __init__(self, content: str):
        self.content = content

    def get_toml_content(self) -> str:
        return self.content

    @classmethod
    def from_file(cls, path: Path) -> Self:
        return cls(path.read_text())

    @classmethod
    def init(cls, workspace_name: str = "example-project") -> Self:
        with TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir) / workspace_name
            workspace.mkdir()
            subprocess.run(["pixi", "init"], cwd=workspace)
            pixi_toml = (workspace / "pixi.toml").read_text()
        return cls(pixi_toml)


class BasicTomlPatch(TomlModification):
    """The intention is to allow arbitrary diffs to also support adding comments
    to the TOML. Maybe that's just hard for marginal gain though."""
    def __init__(self, patch: TomlPatch):
        print(
            "BasicTomlPatch is is experimental and unlikely to work properly (due to the diff library being used, I don't know if its easy to define patches in a way that isn't sensative to line numbering etc.)"
        )
        self.patch = patch

    def get_annotation_and_patch(
        self, cwd: Path
    ) -> tuple[Annotation | None, TomlPatch]:
        return None, self.patch

    @classmethod
    def from_file(cls, path: Path) -> Self:
        return cls(path.read_text())

class PixiCommand(TomlModification):
    def __init__(self, cmd: Command, template: str = DEFAULT_TEMPLATE):
        assert isinstance(cmd, list)
        for i in cmd:
            assert isinstance(i, str)
        assert cmd[0] == "pixi", "This must be a Pixi command"
        # TODO(?) add a check to limit subcommands to ALLOWED_PIXI_SUBCOMMANDS

        self._render_annotation: bool = True
        self.cmd: Command = cmd
        self.template: str = template

    def hide_annotation(self):
        self._render_annotation = False
        return self

    def get_annotation_and_patch(self, cwd: Path) -> tuple[Annotation, TomlPatch]:
        pixi_toml = cwd / "pixi.toml"
        assert pixi_toml.exists(), (
            "pixi.toml file doesn't exist, is this a Pixi workspace?"
        )

        before = pixi_toml.read_text()

        subprocess.run(self.cmd, cwd=cwd)

        after = pixi_toml.read_text()

        patch = diff(before, after)
        annotation = (self.cmd, patch, self.template)
        return annotation, patch


class AnnotatedPixiToml:
    """Annotated Pixi toml example file to be embedded in docs.

    Used to illustrate which commands lead to which diffs in the TOML in a way that's easy to maintain.
    """

    def __init__(self, start: TomlInit, *, then: list[TomlModification]):
        self.start = start
        self.then = then

    def render_to_file(self, output_md: Path) -> None:
        pairs: list[tuple[Annotation | None, TomlPatch]] = []
        with TemporaryDirectory() as tmp_dir:
            tmp_dir = Path(tmp_dir)
            initial_content = self.start.get_toml_content()
            (tmp_dir / "pixi.toml").write_text(initial_content)
            pairs.append((None, diff("", initial_content)))

            for step in self.then:
                pairs.append(step.get_annotation_and_patch(cwd=tmp_dir))

        out = render_md(pairs)
        output_md.write_text(out)


if __name__ == "__main__":
    AnnotatedPixiToml(
        PixiToml.init(),
        then=[
            PixiCommand(["pixi", "add", "xarray"]),
        ],
    ).render_to_file(SCRIPT_FOLDER / "output/xarray.md")

    # AnnotatedPixiToml(
    #     PixiToml.init(),
    #     then=[
    #         PixiCommand(
    #             ["pixi", "add", "xarray", "pandas", "pytest"]
    #         ).hide_annotation(),
    #         PixiCommand(
    #             ["pixi", "workspace", "platform", "add", "linux-64"],
    #             template=(
    #                 "We can really easily modify the template "
    #                 "used to show the annotation! This allows "
    #                 "us to prepend more info if we need to, "
    #                 "or change the format entirely.\n\n" + DEFAULT_TEMPLATE
    #             ),
    #         ),
    #     ],
    # ).render_to_file(SCRIPT_FOLDER / "output/more-complicated.md")


breakpoint()
