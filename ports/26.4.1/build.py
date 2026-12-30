#!/usr/bin/env python3
"""Build the Java 25 Palladium preview with a pinned Purpur binary and sources."""
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

PORT = Path(__file__).resolve().parent
ROOT = PORT.parents[1]
BUILD = ROOT / "build/port-26.4.1"
OUTPUT = ROOT / "dist/palladium-26.4.1-preview.jar"
UPSTREAM = "15e52b8897d4652705086bbbbc1c6e0995338dca"
PKG = Path("gg/tame/palladium")
CONFIG = Path("org/purpurmc/purpur/PurpurConfig.java")
SERVER = "26.4.1/palladium-26.4.1.jar"

def run(*args, cwd=BUILD):
    subprocess.run(args, cwd=cwd, check=True)

def verify(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 for {path}")

def fetch(name, url, digest):
    path = BUILD / name
    if not path.exists():
        partial = path.with_suffix(".part")
        run("curl", "-fsSL", "--proto", "=https", "--proto-redir", "=https", "--retry", "3", url, "-o", partial)
        verify(partial, digest)
        partial.replace(path)
    verify(path, digest)
    return path

def compile_port(src, classes, base, annotations, config):
    common = ROOT / "leaf-server/src/main/java" / PKG
    for folder in ("command", "feature"):
        shutil.copytree(common / folder, src / PKG / folder, ignore=shutil.ignore_patterns("ReloadCommand.java"))
    welcome = PKG / "startup/PalladiumWelcome.java"
    (src / welcome).parent.mkdir(parents=True)
    shutil.copy2(common / "startup/PalladiumWelcome.java", src / welcome)
    (src / CONFIG).parent.mkdir(parents=True)
    shutil.copy2(config, src / CONFIG)
    shutil.copytree(PORT / "src", src, dirs_exist_ok=True)
    run("git", "apply", "--no-index", "--whitespace=error", PORT / "server.patch", cwd=src)
    cp = [base, annotations] + sorted((BUILD / "libraries").rglob("*.jar"))
    run("javac", "--release", "25", "-encoding", "UTF-8", "-proc:none", "-d", classes,
        "-classpath", os.pathsep.join(map(str, cp)), *sorted(src.rglob("*.java")))

def write(z, name, data):
    z.writestr(ZipInfo(name, (1980, 1, 1, 0, 0, 0)), data, compress_type=ZIP_DEFLATED)

def make_server(base, out, classes):
    overlay = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
    with ZipFile(base) as source, ZipFile(out, "w") as jar:
        manifest = "META-INF/MANIFEST.MF"
        data = source.read(manifest).decode()
        fields = {
            "Brand-Name": "Palladium", "Brand-Id": "tame:palladium",
            "Implementation-Title": "Palladium", "Implementation-Version": "26.4.1-preview",
            "Specification-Title": "Palladium", "Specification-Vendor": "tame.gg",
            "Specification-Version": "26.4.1-preview",
        }
        lines = []
        for line in data.split("\r\n"):
            key = line.partition(":")[0]
            if key in ("Build-Number", "Git-Branch", "Git-Commit"):
                continue
            lines.append(f"{key}: {fields[key]}" if key in fields else line)
        overlay[manifest] = "\r\n".join(lines).encode()
        for entry in source.infolist():
            name = entry.filename
            jar.writestr(entry, overlay.pop(name) if name in overlay else source.read(entry))
        for name in sorted(overlay):
            write(jar, name, overlay[name])

def package(clip, server, tmp):
    with ZipFile(clip) as source:
        patches = source.read("META-INF/patches.list").decode().splitlines()
        kind, before, _, _, old, delta, _ = patches[0].split("\t")
        if kind != "versions" or old != "26.4.1/server-26.4.1.jar":
            raise ValueError("Unexpected Paperclip layout")
        with ZipFile(BUILD / "cache/mojang_26.4.1.jar") as bundle:
            vanilla = tmp / "vanilla.jar"
            vanilla.write_bytes(bundle.read("META-INF/versions/" + old))
        verify(vanilla, before)
        patch = tmp / "server.patch"
        run("java", "-Xmx2G", "-Djbsdiff.compressor=gz", "-cp", clip,
            "paperclip.libs.io.sigpipe.jbsdiff.ui.CLI", "diff", vanilla, server, patch)
        digest = sha256(server.read_bytes()).hexdigest()
        patches[0] = "\t".join([kind, before, sha256(patch.read_bytes()).hexdigest(), digest, old, delta, SERVER])
        updates = {
            "META-INF/versions/" + delta: patch.read_bytes(),
            "META-INF/patches.list": ("\n".join(patches) + "\n").encode(),
            "META-INF/versions.list": f"{digest}\t26.4.1\t{SERVER}\n".encode(),
        }
        result = tmp / OUTPUT.name
        with ZipFile(result, "w") as jar:
            for entry in source.infolist():
                name = entry.filename
                jar.writestr(entry, updates.pop(name) if name in updates else source.read(entry))
            if updates:
                raise ValueError("Missing Paperclip entries")
    run("java", "-Dpaperclip.patchonly=true", "-jar", result)
    verify(BUILD / "versions" / SERVER, digest)
    OUTPUT.parent.mkdir(exist_ok=True)
    result.replace(OUTPUT)
    fingerprint = sha256(OUTPUT.read_bytes()).hexdigest()
    OUTPUT.with_suffix(".jar.sha256").write_text(f"{fingerprint}  {OUTPUT.name}\n")
    print(f"{fingerprint}  {OUTPUT}")

def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    clip = fetch("purpur.jar", "https://api.purpurmc.org/v2/purpur/26.4.1/2670/download",
                 "057b7eeedcccbab8c84f9af99280e6ad1801286f06b344e9b5301a19a9edca5a")
    config = fetch("PurpurConfig.java", f"https://raw.githubusercontent.com/PurpurMC/Purpur/{UPSTREAM}/purpur-server/src/main/java/{CONFIG}",
                   "94860fe5bfdf7a5f4d5f37648de4f5c11fe686b80dd2f5f412638f5fa2c1218c")
    annotations = fetch("annotations.jar", "https://repo.maven.apache.org/maven2/org/jetbrains/annotations/26.0.2/annotations-26.0.2.jar",
                        "2037be378980d3ba9333e97955f3b2cde392aa124d04ca73ce2eee6657199297")
    run("java", "-Dpaperclip.patchonly=true", "-jar", clip)
    base = BUILD / "versions/26.4.1/purpur-26.4.1.jar"
    verify(base, "2810aa19e220342b073023d9a2324cab2c83eca86bb58894525f85bbb2fa0cb7")
    with tempfile.TemporaryDirectory(dir=BUILD) as folder:
        tmp = Path(folder)
        compile_port(tmp / "src", tmp / "classes", base, annotations, config)
        make_server(base, tmp / "server.jar", tmp / "classes")
        package(clip, tmp / "server.jar", tmp)

if __name__ == "__main__":
    main()
