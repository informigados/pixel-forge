# Roadmap

Pixel Forge prioritizes local media processing, reliable output and reproducible releases. These items are candidates for future versions.

| Area | Next work | Acceptance criteria |
| --- | --- | --- |
| Distribution | Apple Developer ID signing and notarization, additional Linux targets such as AppImage or Flatpak, and ARM64 Linux packaging | Verify installation on clean machines and keep configuration and outputs across upgrades. |
| Hardware encoding | Evaluate VideoToolbox, NVENC, Quick Sync and AMF | Test with real devices and workloads. Measure speed and output quality, surface encoder selection, and fall back to CPU when initialization fails. |
| Batch queue | Add item-level progress, cancellation and ordering, then evaluate pause/resume | Preserve originals and clean up partial outputs. Test cancellation during encoding and shutdown. |
| Sentinel throughput | Use a bounded queue with configurable concurrency and deduplicate file events | Avoid processing incomplete files. Recover cleanly from failures, shutdowns and repeated filesystem events. |
| Batch naming and user presets | Add validated templates and persistent user presets | Preview output names, prevent traversal and collisions, and preserve saved presets across upgrades. |
| Watermarks and framing | Add text or image watermarks, aspect-ratio cropping and optional background fill | Preview results and verify transparency, orientation and color handling. |
| Animated GIF and SVG | Preserve timing and transparency in GIFs. Evaluate a constrained SVG rasterizer | Bound resource use and keep SVG external resource loading disabled. |
| System tray | Add explicit preferences for background monitoring and a clear Quit action | Validate close, minimize and shutdown behavior separately on each desktop. |
