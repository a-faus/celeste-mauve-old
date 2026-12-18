"""Check the exact Mauve (Old) mod set and browser runtime."""
from __future__ import annotations

import gzip
import hashlib
import json
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "public-site"

EXPECTED_LABELS = ["Mauve (Old)", "Brokemia Helper", "Maddie's Helping Hand", "Isa's Grab Bag", "Contort Helper", "VivHelper", "Gravity Helper", "Mauve (Old) Auto-Start"]

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def main() -> None:
    manifest = json.loads((SITE / "package-manifest.json").read_text(encoding="utf-8"))
    executable = manifest["celesteExecutable"]
    assert executable == {"url": "https://a-faus.github.io/celeste-browser/data/Celeste.exe", "size": 2573824, "sha256": "3ee734ec8c767f638e9a7c2cbc07109f0a0bf1eb1973dbe447e99144ca9e7dd9"}
    runtime = manifest["everestRuntime"]
    assert runtime["id"] == "everest-framework-v2-6722"
    assert runtime["version"] == "1.6722.0"
    assert len(runtime["chunks"]) == 1
    chunk = runtime["chunks"][0]
    archive = SITE / chunk["url"].removeprefix("./")
    assert archive.is_file()
    assert archive.stat().st_size == chunk["size"] == runtime["bytes"]
    assert sha256(archive) == chunk["sha256"]
    required = {"CustomCeleste.dll", "Celeste/Everest/Celeste.Mod.mm.dll", "Celeste/Everest/Celeste.Mod.mm.deps.json", "Celeste/Everest/MMHOOK_Celeste.dll", "Celeste/Everest/MonoMod.RuntimeDetour.dll", "Celeste/Everest/MonoMod.Core.dll", "Celeste/Everest/LICENSE.txt", "FNA.dll", "Microsoft.Xna.Framework.dll"}
    names = []
    with gzip.open(archive, "rb") as compressed, tarfile.open(fileobj=compressed, mode="r|") as package:
        for member in package:
            name = member.name.removeprefix("./")
            if name == "Celeste/Everest/Celeste.Mod.mm.dll":
                assert hashlib.sha256(package.extractfile(member).read()).hexdigest() == runtime["assemblySha256"]
            elif name == "Celeste/Everest/MMHOOK_Celeste.dll":
                assert hashlib.sha256(package.extractfile(member).read()).hexdigest() == runtime["hookSha256"]
            path = PurePosixPath(name)
            assert member.isfile() and not path.is_absolute() and ".." not in path.parts
            assert not {part.lower() for part in path.parts}.intersection({"saves", "cache", "logs", "backups", ".git"})
            assert not name.lower().endswith((".celeste", ".pdb", ".log", ".sum", ".check"))
            names.append(name)
    assert len(names) == runtime["files"] == len(set(names))
    assert required.issubset(names)
    assert not any("randomizer" in name.lower() or "/mods/" in name.lower() for name in names)
    mods = manifest["requiredMods"]
    assert [item["label"] for item in mods] == EXPECTED_LABELS
    assert len({item["file"] for item in mods}) == len(mods)
    map_archive = SITE / mods[0]["url"].removeprefix("./")
    assert mods[0]["url"] == "./mods/MauveOld.zip"
    assert map_archive.is_file()
    assert map_archive.stat().st_size == mods[0]["size"]
    assert sha256(map_archive) == mods[0]["sha256"]
    assert all(item["url"].startswith("https://filecache") for item in mods[1:-1])
    assert all("/mmdl/" not in item["url"] and "drive.google.com/uc?" not in item["url"] for item in mods)
    auto_start = mods[-1]
    auto_archive = SITE / auto_start["url"].removeprefix("./")
    assert auto_start["url"] == "./mods/MapAutoStart.zip"
    assert auto_archive.is_file() and auto_archive.stat().st_size == auto_start["size"]
    assert sha256(auto_archive) == auto_start["sha256"]
    with zipfile.ZipFile(auto_archive) as package:
        assert set(package.namelist()) == {"everest.yaml", "PublicMapLauncher.dll"}
        assert b"DLL: PublicMapLauncher.dll" in package.read("everest.yaml")
        assert "smootheeo/mauveo".encode("utf-16le") in package.read("PublicMapLauncher.dll")
    boot = (SITE / "public-boot.mjs").read_text(encoding="utf-8")
    assert "public-celeste-ranked-v1" in boot
    assert 'await ensureCelesteExecutable(root, manifest.celesteExecutable);' in boot
    assert "Downloading the shared Celeste executable" in boot
    assert "source.sha256.toLowerCase()" in boot
    assert "manifest.celesteExecutable" in boot
    game_page = (SITE / "game.html").read_text(encoding="utf-8")
    assert "Select Celeste file manually" in game_page
    assert "opens Mauve (Old) after setup" in game_page
    assert "No Steam installation is needed on this Chromebook." in game_page
    assert "orig/Celeste.exe" not in game_page
    assert "await writeBytes(root, 'Celeste.exe', bytes)" in boot
    assert "'celeste.dll'" in boot
    assert "'.PublicCelesteAssembly-v1'" in boot
    app_path = next(path for path in (SITE / "assets").glob("app-*.js") if path.name in boot and "/libsdl/Celeste/Mods" in path.read_text(encoding="utf-8"))
    app = app_path.read_text(encoding="utf-8")
    assert "public-celeste-ranked-v1" in app
    assert "public-celeste-mauve-v1" not in app
    assert "browser mod archives into" in app
    assert "DecompressionStream" in app
    assert "Preparing writable Celeste layout" in app
    assert "Mounted the persistent Celeste package at /libsdl" in app
    assert "t.unlink(e),t.writeFile(e,u)" in app
    assert "Copied verified Everest runtime files into the game folder" in app
    assert "Copied Celeste executable and patched assembly into memory" in app
    assert "Prepared the writable save path and this launcher's mod folder" in app
    assert "Saves" in app
    assert (SITE / "_framework" / "dotnet.native.vwx8rc7ccu.wasm0.gz").is_file()
    assert "Celeste runtime initialization failed" in app
    assert "Unexpected files in the temporary Celeste folder" not in app
    assert app_path.name in boot
    assert f"{app_path.name}?mauve-old-mods-v42" in boot
    assert "__CELESTE_LAUNCHER_MODE__ = MODE" in boot
    assert "__CELESTE_DOTNET_URL__" in boot
    assert "dotnet-vanilla.js" in boot
    assert (SITE / "_framework" / "dotnet-vanilla.js").is_file()
    page = (SITE / "game.html").read_text(encoding="utf-8")
    assert "assets/app-C4OZP-O4.css" in page
    assert "const EXPECTED_MOD_COUNT = 8;" in boot
    assert "public-boot.mjs?mauve-old-mods-v49" in page
    assert "await root.getFileHandle('.ContentExists', {create:true})" in boot
    assert "fs.readdir('/libsdl/Celeste/Mods')" in boot
    assert "fs.readFile(`/libsdl/Celeste/Mods/${pkg.file}`)" in boot
    assert (SITE / "assets" / "epoxy-Cjynsanz.wasm").is_file()
    assert (SITE / "assets" / "xxh64.worker-h-Uzlk9U.js").is_file()
    assert "installEverestRuntime(root, manifest.everestRuntime)" in boot
    assert "backupAndRemoveLegacyCelesteDll(root)" in boot
    assert "prepareExecutablePatchSource()" in boot
    assert "verifyEverestAssembliesInOPFS" in boot
    assert "syncEverestAssembliesToWasm" not in boot
    assert "verifyMountedModArchives" in boot
    assert "pkg.assemblySha256" in boot
    assert "hookFile.size > 0" in boot
    assert "location.reload()" in boot
    assert "await removeObsoleteMods(modsFolder, mods)" in boot
    assert "installOfficialMod(modsFolder, legacyMods" in boot
    runtime = (SITE / "_framework" / "dotnet.native.mauve-old-v1.js").read_text(encoding="utf-8")
    assert 'shared-saves.mjs?mauve-saves-v6' in runtime
    assert 'installSaveRouting("mauve-old")' in runtime
    assert '"name": "dotnet.native.mauve-old-v1.js"' in (SITE / "_framework" / "dotnet-vanilla.js").read_text(encoding="utf-8")
    assert "PatchCeleste(true)" in boot
    assert "launcher-v9" in boot
    assert "fs?.readFile?.('/libsdl/CustomCeleste.dll')" in boot
    assert "fs?.readFile?.('/libsdl/Celeste/Everest/MMHOOK_Celeste.dll')" in boot
    assert "await writeBytes(root, 'CustomCeleste.dll', patchedAssembly)" in boot
    assert "await writeBytes(everestFolder, 'MMHOOK_Celeste.dll', generatedHook)" in boot
    assert "await writeBytes(root, 'MMHOOK_Celeste.dll', generatedHook)" in boot
    assert "markerValue === expectedMarker" in boot
    assert "markerValue === pkg.id" in boot
    assert "await syncEverestLoaderAssemblies(root)" in boot
    saves = (SITE / "shared-saves.mjs").read_text(encoding="utf-8")
    assert "mode === 'vanilla'" in saves
    assert "public-celeste-${mode}-mods-v1" in saves
    assert "hell-gym" in saves and "mauve-old" in saves
    assert "'Celeste.Mod.mm.dll', 'MMHOOK_Celeste.dll'" in boot
    assert "prepatched-everest-ready-v1" not in boot
    assert "globalThis.__CELESTE_LAUNCHER_BRANDING__" in boot
    assert "name: 'Mauve (Old)'" in boot
    print("PASS: exact 8-archive mod list, Mauve Old auto-start package, and Everest 1.6722.0 runtime.")

if __name__ == "__main__":
    main()
