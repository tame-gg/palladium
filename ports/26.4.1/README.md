# Palladium 26.4.1 preview

Built from tame-gg/palladium main at e1f04c8. This separate Java 25 target uses Purpur 2670 (experimental, commit 15e52b8) and its Paper 26.4.1 base. The original Gradle tasks still build the 1.21.11 target. The preview is for staging only.

## Build from the repository root

Use JDK 25, Python 3.10+, Git and curl on Linux or macOS.

```sh
java -version
python3 ports/26.4.1/build.py
```

The build checks the SHA-256 of its pinned upstream Paperclip, PurpurConfig source and annotation library. It applies server.patch to a temporary copy of the Palladium command and feature sources, compiles them and the command registration hook against the published server, creates a new Paperclip delta, and verifies that the delta reconstructs the expected server. This path does not require decompiling Minecraft. Output is dist/palladium-26.4.1-preview.jar and its .sha256 file.

## Test

Run the JAR in an empty directory with Java 25. Back up all worlds first and use a separate test world. Follow the Minecraft EULA prompt. After the console reports ready, run the status check with the correct address and port.

```sh
python3 ports/26.4.1/check_status.py 127.0.0.1 24454
```

The test requires protocol 779, Palladium 26.4.1 and a matching pong. On the server console, run `palladium version`, `palladium health`, `palladium mspt compact` and `palladium perf all`.

## Scope

This preview carries forward Palladium's command dispatcher, permission checks, diagnostics, support export, health and server tick reports. It uses the Purpur scheduler and world implementation. Leaf async pathfinding, async chunk send, player-data save, multithreaded tracking, parallel world ticking, per-world MSPT, Gale reload, and other 1.21.11 engine patches are not ported. The related diagnostic commands report unavailable. Test plugin compatibility independently. Do not use a 26.4.1 world with an older server.

The original Palladium, Leaf and upstream licenses and attribution apply. See LICENSE.md and the Purpur source at https://github.com/PurpurMC/Purpur/tree/15e52b8897d4652705086bbbbc1c6e0995338dca.
