from annotated_pixi_tomls import AnnotatedPixiToml, PixiToml, PixiCommand
from pathlib import Path

if __name__ == "__main__":
    # --8<-- [start:example1]
    AnnotatedPixiToml(
        PixiToml.init(),
        then=[
            PixiCommand(["pixi", "add", "xarray"]),
        ],
    ).render_to_file(Path("docs/pixi-tomls/generated-annotated/output/example1.md"))
    # --8<-- [end:example1]

    # --8<-- [start:example2]
    AnnotatedPixiToml(
        PixiToml.init(),
        then=[
            PixiCommand(["pixi", "workspace", "name", "set", "geospatial-analysis"]),
            PixiCommand(
                ["pixi", "workspace", "platform", "add", "linux-64", "osx-arm64"]
            ),
            PixiCommand(
                ["pixi", "add", "xarray", "python", "geopandas", "libnetcdf", "gdal"]
            ),
            PixiCommand(
                ["pixi", "task", "add", "hello", 'echo "say hello to the world"']
            ),
        ],
    ).render_to_file(Path("docs/pixi-tomls/generated-annotated/output/example2.md"))
# --8<-- [end:example2]

# --8<-- [start:example3]
# We could use another example here!
# --8<-- [end:example3]
