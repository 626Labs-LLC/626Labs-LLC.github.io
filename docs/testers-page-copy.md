# /testers/ copy draft

Drafted 2026-12-22 for Este's review. Nothing here is on the site. Pitches and needs come from the
nine open calls in `626Labs-LLC/testers`, updated where an app has shipped since the call was
written. Card order and layout follow the 2026-12-08 plan. Every card also gets two buttons that
aren't repeated below: **Discord thread** and **GitHub issue**.

## Search and sharing

- **Page title:** Testers wanted: try our apps before everyone else | 626Labs
- **Description:** Free apps from 626Labs that need testing on more machines: Windows on Arm, Mac, Linux, phones and the browser. Pick one, run a short checklist, say what broke.
- **Link preview title:** Testers wanted at 626Labs

## Top of the page

- **Small label:** Testers wanted
- **Headline:** It works on our machines. Try it on yours.
- **Intro:** Most of these apps have been tested on only a few setups. Pick one, run a short checklist, and tell us what happened, even if nothing broke.
- **Buttons:** Join the Discord · Report on GitHub
- **Fine print:** Testing is free. Some apps need an account or subscription you may already have, and each card says so.

## Featured card

### Code-Wrap
Your year in code, played back as story cards from the agent logs and git history already on your machine. Nothing is uploaded.

- **Command:** `npx @626labs/code-wrap`
- **Needs:** Windows, Mac or Linux with Node 20.11 or newer. A long Codex, Gemini CLI or Antigravity history helps most.
- **Button:** See Code-Wrap → `/code-wrap/`

## The other cards

### Sanduhr für Claude
A desktop widget that shows how fast you're using your Claude plan and whether it will last until the reset.

- **Needs:** A Windows on Arm laptop first, then any Mac on macOS 14 or newer. You need a paid Claude plan.
- **Button:** Get Sanduhr → `/sanduhr/`

### 626 Mod Launcher
Point it at a PC game and turn mods on or off with a switch. Turning a mod off moves its files aside instead of deleting them.

- **Needs:** Windows x64 and a modded game: Bethesda, Unreal, FromSoft, BepInEx or Stardew Valley.
- **Button:** Get the launcher → `/mod-launcher.html`

### Right Click PNG
Right-click a .webp, .avif or .heic file and turn it into a PNG, without an online converter.

- **Needs:** A regular Windows 11 x64 release, not an Insider build. Laptops and small screens especially.
- **Button:** Get Right Click PNG → `/rtclickpng.html`

### SnapSnip
Names your Windows screenshots after the app and window they came from, so you can find them later.

- **Needs:** Windows 11 x64. More than one monitor, or a lot of screenshots, is ideal.
- **Button:** Get SnapSnip → `/snapsnip.html`

### RBX15 Classic Shirt and Pants Maker
Design Roblox classic shirts and pants on the exact template, with a 3D preview as you work.

- **Needs:** Windows x64. People who make Roblox clothing, and anyone who used version 4.
- **Button:** Get RBX15 → `/rbx15.html`

### Celestia 3
Astrology that reads the actual sky. It also publishes an English translation of the Picatrix made from the Arabic, and no scholar of classical Arabic has read it yet.

- **Needs:** Readers of classical Arabic most of all. Then native Spanish and Japanese speakers, to check the app in their language.
- **Button:** Read the Picatrix → `https://celestia.626labs.dev/learn/picatrix`

### We See You At The Movies
Prove you saw the film by playing its trivia, then build a rank and a profile. The new LineUp game needs players most.

- **Needs:** A phone, a free account, and a good memory for movie quotes.
- **Button:** Open the app → `https://wsyatm.626labs.dev`

### Vibe plugin canaries
Try Claude Code plugin updates before they reach the marketplace.

- **Needs:** Claude Code, and a throwaway folder to run them in.
- **Button:** See the plugins → `/plugins/`

## How testing works

1. **Pick an app.** Choose one that fits the machine in front of you.
2. **Run its checklist.** Each one is five steps, and it's in the app's Discord thread and GitHub issue.
3. **Say what happened.** Post in the thread or file a report on GitHub. "It all worked" is a useful report.
4. **Keep private things private.** Leave real names, project names, keys and account details out of text and screenshots.

**Closing line:** Reports from Discord are copied to GitHub, so everything ends up in one place, and every report gets read.
