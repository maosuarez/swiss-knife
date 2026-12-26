## Decisions

- **PySide6-Essentials**: chosen by the user; it covers widgets, clipboard, and drag and drop without the larger add-on modules.
- **Reuse, do not reimplement**: pages call pure functions from `swiss_knife/tools/`. The GUI may import tools; tools never import the GUI.
- **Slow work runs off the UI thread**: compression and spell-checking run in a `QThread`. A `threading.Event` cancels ffmpeg, and `sys.exit()` calls are converted into errors. This avoids depending on a separate CLI process, which could leave ffmpeg running when killed.
- **Component detection reads `DEPENDENCIAS` and `BINARIOS`**, so new tools appear without a second list.
- **Packaging**: PyInstaller in one-folder mode on a Windows runner, wrapped by an installer. PyInstaller does not cross-compile from Linux.

## Risks

- A frozen app cannot `pip install` into itself. Heavy tools would need a separate Python environment managed by the app; this is deferred.
- ffmpeg is required for video. Bundling it needs a license review; until then the components page guides installation.
