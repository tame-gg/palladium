# December 2026 compatible refresh

The current server stays on Minecraft **1.21.11 and Java 21**. Paper and Purpur now develop Minecraft 26.4.x and Leaf's 26.4.x branch is developmental. A full game-version migration requires a separate Paperweight/mappings, Java, patch-stack and plugin-compatibility effort, with world backups and staging.

## Reviewed matching version branches

- [Paper 1.21.11](https://github.com/PaperMC/Paper/tree/ver/1.21.11): `55000b168182ade302b22cdcd118e8d11547fb89`. Updated from `c5eb0790f199da6c38d0a650e1e5cd5415b28185` for reverted block drops and transport container validation. Archived the superseded rooted dirt patch.
- [Purpur 1.21.11](https://github.com/PurpurMC/Purpur/tree/ver/1.21.11): `f57bd8659b5c3cbaf03984ee5a8ecdcc0849040a`. Palladium's combined Purpur patch already includes the axolotl air-supply fix, per-mob loot-pickup override and the tinted-glass beacon fix. The combined Minecraft patch also includes the Wither riding and copper golem shulker nesting fixes.
- [Leaf 1.21.11](https://github.com/Winds-Studio/Leaf/tree/ver/1.21.11): `d2ef60bf2ee05bac90637280f30273a8308a6b3a`. Selected compatible backports preserve author headers.

## Backports in this change

- [Leaf 8bd1352](https://github.com/Winds-Studio/Leaf/commit/8bd1352) removes the global activation-range lock, isolates redstone signal flags per world tick thread and submits slow worlds first when parallel ticking has fewer threads than worlds. Parallel ticking stays opt-in.
- [Leaf 0ab8574](https://github.com/Winds-Studio/Leaf/commit/0ab8574) skips disabled protocol registrations and restores the packet read position for vanilla fallback on non-strict decode errors.
- Spawn-selection avoids a second spawn-list calculation for a newly selected mob, only when there are no PreCreatureSpawnEvent listeners. Later placements and listeners retain the existing recheck.
- POI traversal uses a bounded bitset for visited sections and unrolled cardinal neighbor checks. Very large searches fall back to sparse storage to avoid excessive dense allocation.
- Paper locator-bar disabled path avoids unnecessary waypoint processing. Verify gamerule transitions and parallel-world ticking before release.
- Reset tree capture after failed bone meal use. Propagate plugin cancellations of block destruction when creating End portals, platforms and podiums.
- Use `-DPalladium.disable-vanilla-debug-feature=true` to skip vanilla debug subscription work. The default retains per-tick updates to avoid stale subscriber lists.
- Limit debug subscription and item component collection sizes to their upstream bounds.
- Correct piercing-arrow hit ordering for entities whose actual collision points differ from their position.
- Paper's unsupported ticking options provide per-world controls for intentionally disabling chunk or block-entity ticking. Both settings default to enabled. Disabling them changes gameplay. Restart after changing them and test behavior.

Crash reports, watchdog diagnostics, player skull logging, startup output and Chinese documentation now identify Palladium. Existing package compatibility, legacy configuration keys and upstream notices remain intact.

## Deferred work

- Test Java 25, the newer game protocol, plugin APIs, world migration and the full patch stack on a separate 26.x branch. Never open production worlds with the migration build.
- Keep the current region format until read-only Linear v2 and format migration can be tested against disposable world copies. Changes to disconnect handling, authentication events and off-thread command construction also require client and plugin integration tests.
- Preserve the full tile entity count. The upstream shortcut counts only ticking entities, which would underreport totals when ticking is disabled.

## Reproduction

Start at Palladium commit `0f6104592c02cd40c66c8efbf29d0829405dafcb`. Apply the distributed diff from the repository root using `git apply --index --whitespace=nowarn <patch-file>`. The diff header records the expected result of `git write-tree`. Single-space context lines inside nested patch files must be preserved.

## Cloud verification

The API compiled on Java 21. Paperweight applied the server patches with three unavailable dependencies excluded temporarily from the runtime source lookup. The checkout retains all three runtime dependencies. The generated Minecraft tree matched a second Git replay of the remaining patches after the tracker context adjustment. A Java 21 parser checked 6,666 generated and project source files. Eleven standalone JUnit tests passed across section visitation, the feature catalog, bounded execution and the queue.

The standard build requires ConfigurationMaster-API and the spark-api and spark-paper snapshots from the Leaf Maven repository. That endpoint returned HTTP 502 during verification. No playable jar or server performance measurement was produced.

## Release gate

Run `bash scripts/checkPatches.sh`, `./gradlew applyAllPatches`, `./gradlew check` and `./gradlew createMojmapPaperclipJar`. Exercise natural spawning with and without plugin listeners, POI path traversal and villagers, locator gamerule toggle with multiple worlds, debug codec rejection and normal client behavior, piercing arrows through large entities and optional ticking controls in a disposable world. Also test cancelled End portal creation, redstone isolation across busy worlds, strict and non-strict payload decoding, and failed bone meal use. Record before/after Spark profile results before claiming a measured speedup.
