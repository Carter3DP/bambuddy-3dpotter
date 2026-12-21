# What's new in 3DPotter Bambuddy

This file tracks features added or changed in the 3DPotter fork of Bambuddy. The upstream release history is in [CHANGELOG.md](CHANGELOG.md).

## Bambuddy 1.3.2

This fork includes upstream Bambuddy 1.3.2. Working Hours and Queue Forecast remain in Workflow settings alongside the new printer order for any-model jobs.

## Working Hours

Configure a daily schedule in **Settings → Workflow → Queue & Dispatch → Working Hours**. Times use the Bambuddy server's `TZ` setting. If the end time is earlier than the start time, the window closes the following day.

- **Queue scheduling.** During Working Hours, the scheduler prioritizes eligible jobs estimated to finish before closing. If no eligible job fits, the scheduler falls back to the normal queue order. The queue and timeline reflect the dispatch order.
- **Per-job control.** A clock and **Moved by Working Hours** badge identify jobs whose order changed. Drag a job or use its mobile move arrows to reserve a position for the current window. Click its **Manual position** badge to return it to automatic ordering. These moves leave the saved normal queue positions intact.
- **Between-print warming.** If **Keep bed warm between prints** and Working Hours are both enabled, Bambuddy holds the bed warm only during the working window and releases the hold on the next scheduler check after closing. With Working Hours disabled, the existing warming rules apply at any time. Preheat and heat soak for a print about to start can still run after hours.
- **After-hours power off.** Outside Working Hours, an idle printer or one awaiting plate clear can power off through its enabled printer power plug when Auto Off is on. The plug's delay starts when the scheduler first sees the printer idle after closing. Temperature-mode plugs use their nozzle threshold. A print, upload, or drying cycle takes priority, and reopening resets the idle timer.

### End-of-day queue behavior

Use **Change the queue at the end of the working day** to choose what happens at closing.

| Setting | Behavior |
| --- | --- |
| **Off — Keep the queue as is** | Keep the last order the scheduler observed during Working Hours, including manual placements. If there is no saved order for the window, use the normal queue order. |
| **On → Restore the queue** | Use the normal queue order, including Shortest Job First if enabled. This is the default. |
| **On → Longest job that fits before opening** | Start the longest eligible job estimated to finish before the next window opens. If no eligible job fits, dispatch follows the normal queue order, including Shortest Job First if enabled. Longer jobs and jobs without an estimate remain eligible. |

Turning off Working Hours itself returns the queue to normal ordering.

PostgreSQL upgrades now align the Working Hours manual-position default with fresh installs. Existing queue positions and manual placements are preserved.

## Color match threshold

Set **Color match threshold (%)** in **Settings → Workflow → Default Print Options**. It applies to queued jobs and virtual printer jobs that use **Force color match**. The default of **0%** requires the exact hex color. Intermediate values allow that percentage of the full range of difference in each red, green, and blue channel. **100%** allows any color. Material type and existing filament variant checks still apply.
## Offline printer filament matching

Bambuddy saves the last reported AMS and external spool filament for each printer across restarts. Model-based queue jobs use that reading to skip offline printers with incompatible filament, including when deciding which printer to wake with a smart plug. When a compatible printer is busy, the queue shows that printer instead of listing incompatible offline printers.

## Runout spool accounting

When you assign a tracked replacement to the same tray during a confirmed filament-runout pause, Bambuddy charges the outgoing spool up to its tracked remaining weight. The replacement takes the balance of the print usage. Built-in inventory and Spoolman both support this. Ordinary swaps and runouts without a known remaining weight use the existing layer-based split.

## Docker images

The [Docker publishing workflow](.github/workflows/docker-publish.yml) builds `linux/amd64` and `linux/arm64` images for `ghcr.io/carter3dp/bambuddy-3dpotter`. It runs on pushes to `main`, version tags beginning with `v`, and manual runs. A manual run uses the selected branch name as a tag, with characters such as `/` replaced by `-`.

To build the Working Hours branch, select `feat/working-hours-dispatch` in **Actions → Build and publish image → Run workflow**. When the run succeeds, the branch image is `ghcr.io/carter3dp/bambuddy-3dpotter:feat-working-hours-dispatch`.

## Offline filament in virtual printers

A virtual printer linked to one physical printer reports its last saved AMS and external spool layout to slicers when that printer is offline. The printer must have reported its trays after this update so the snapshot includes slot IDs.

## Lowest remaining spool for slicer mappings

Enable **Workflow → Default Print Options → Prefer lowest-weight AMS spool** to check live AMS slots before dispatching a queued print that uses a saved slicer AMS mapping. The toggle defaults to off, which keeps the slicer’s selection. It can substitute a lighter spool with the same material, colour and filament profile when both spools have comparable readings. It uses remaining grams from Bambuddy inventory or Spoolman when both slots are tracked, or compares AMS-reported remaining percentages when either slot lacks a tracked weight. It keeps the slicer's pick when it cannot compare readings or when AMS Filament Backup is explicitly off. External spool picks keep their existing behaviour. Runout accounting uses the tray Bambuddy actually dispatched.

## Maintaining this file

Update this file in the same pull request whenever a fork feature is added or its behavior changes. Extend the relevant section or add one for a new feature. Include where to find the feature, its default behavior, and any setup or upgrade steps users need.

## Linked-drive trash

In **Settings → General → File Manager**, set the trash folder name (default `.bambuddy-trash`) and how many days deleted files should stay in trash (default 30). Bambuddy creates the folder on each writable linked drive when first needed. Single-file deletes, bulk deletes, and File Manager auto-purge move eligible linked files there. Restore returns a file to its original location, and the trash sweeper removes expired files. Read-only shares cannot be modified. Removing a linked folder disconnects it without deleting its contents. Restore or empty that folder’s trash before disconnecting it.

The trash retention field uses the shared number input and saves valid changes immediately, including changes made with its increment and decrement arrows.

The configured trash folder may already contain files. Bambuddy stores each deleted file in a unique subfolder and expires only its tracked trash entries.

## Virtual printer certificate installer

In **Settings → Virtual Printer → Slicer certificate**, download the Windows or Linux / macOS script to add this Bambuddy instance’s certificate to Bambu Studio or OrcaSlicer. Run it on the slicer computer. Windows reapplies the certificate after updates via a scheduled task. On Linux and macOS, run the script again after a slicer update.

The script can also add enabled virtual printers visible to the user. Automatic setup requires Bambu Studio 2.7.1 or newer, or OrcaSlicer 2.3.0 or newer. Open the slicer once, close it, then run the script. Bambuddy includes the access codes you have permission to export, and the script fills them in automatically. If a code is unavailable, the script asks for it. Keep your downloaded script private because it may contain access codes. The Windows scheduled task stores a certificate-only copy. On Linux and macOS, automatic setup also requires Python 3.
