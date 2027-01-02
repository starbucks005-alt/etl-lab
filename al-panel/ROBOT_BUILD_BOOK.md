# ETL Robot Build Book

Designed and built by Dr. O, Emerging Tech Lab.

This book is laid out the way Dr. O asked on 2026-11-12: first what the book is, what an ETL AI robot is and what it is built on; then the kinds of robots ETL makes; then one chapter for each robot. The twins, Astro and Astri, share one chapter.

The day by day bench notes stay in `al-panel/pi/README.md` (the bench log). Each chapter here lists the bench log sections that belong to that robot, so nothing in the log was moved or rewritten. Where a fact is not known yet, the chapter says so and leaves a line for Dr. O to fill in.

---

## Part 1. Overview

### 1.1 What this book is

A build book for ETL robots: what each robot is, what it is built on, the parts and the 3D printed pieces it needs, the order the build goes in, and what is still open. It is written so somebody who has never built an ETL robot can follow it.

The step by step photo guide for A.L.I.C.E. (one Word document, "ALICE build guide") follows the same build as Chapter 2.

### 1.2 What an ETL AI robot is

An ETL AI robot is a body with a small computer inside it that listens, talks, looks and moves. What they share, from the robots built so far (A.L.I.C.E. and Astra-9 Lite):

- **A Raspberry Pi** inside the body, running the robot's panel software (`al-panel/pi`). A.L.I.C.E., Astra-9 and Astrad have a Pi 5. Astra-9 Lite has a Pi 4.
- **A voice.** Each robot has its own voice, from Azure or ElevenLabs. A.L.I.C.E.'s voice is ElevenLabs only.
- **Listening.** Microphones, so visitors can talk to the robot, and voice recognition for registered voices.
- **A neck that turns.** One servo (MG996R) on a servo board, with the head-turn stack in Section 1.4.
- **Eyes.** Most robots have two rings of lights behind the eyes. A.L.I.C.E. has moving eyes instead, and the Guardians have a single camera lens.
- **A panel.** A web page for each robot (`al-panel/index.html`, listed in `al-panel/robots.json`) to set the voice, the eyes, the mode and more.
- **A life.** Every robot has a name, a family and a backstory. If somebody asks whether a robot is a real person, it says no.

### 1.3 Host bodies

The host body is what the robot is built into. There are two kinds:

- **Mannequins.** Store display mannequins, fiberglass, opened up to take the electronics. A.L.I.C.E. is a full body posable mannequin (RoxyDisplay FFXF, from American Dress Forms on eBay). The dogs are Sunraymascota fiberglass dog mannequins. The twins and the 10-year-old are child mannequins. Panels cut with a Dremel (1/8 in kerf) are held back on with magnet tabs (Section 1.4).
- **3D printed bases.** _Dr. O to fill in: which robots stand on a 3D printed base, and what the base is._

**No soldering (Dr. O, 2026-11-20: "no soldering. THIS IS A RULE.").** Every connection is a plug, a jumper wire on a header pin, a screw terminal, a WAGO, or a heat-shrink solder seal connector closed with the heat gun.

### 1.4 What the adult and child mannequin robots share

From Dr. O's build book update of 2026-11-12. The full text, with all measurements, is the "Build book update" section at the end of the bench log.

- **Print settings for every printed part:** Snapmaker U1, Snapmaker PLA, textured PEI plate, supports OFF, 4 walls, 40% infill.
- **3D printer files:** `al-panel/3D_printer_files/stl`, with the scripts that made them in `al-panel/3D_printer_files/scripts`.

| File | What it is | Used on |
|---|---|---|
| spinner_v3.stl | Spinner: 7 mm plate + 8 mm D post through swivel | Head-turn, all robots |
| head_disc_v4.stl | 73 mm head disc with 4 swivel holes (40 mm square, #6) | Head-turn |
| deck.stl | Deck epoxied in torso neck (r 36.75, 7 mm) | Head-turn |
| servo_plate.stl | Hanging MG996R plate on two #6 bolts + nuts (~25.5 mm gap, adjustable) | Head-turn |
| ted_adapter.stl | Horn plate, hex pocket for 1/4 in bolt head | Ted |
| astra_adapter.stl | Horn plate, hex pocket for 3/8 in bolt head | Astra |
| magnet_tab.stl | Single magnet tab | Head and back panels |
| magnet_tabs_x8.stl | 8 tabs (one test plate) | Test fit |
| magnet_tabs_x40.stl | 40 tabs, 5 x 8 grid | 5 robots x 2 panels x 4 tabs |
| alice_face_plate_fit_test_v4 (.3mf in `3D_printer_files/3mf`, .stl in `stl`) | Drilling guide for the #6-32 screws, for a 5/32 inch bit, already in print position. Print first, any color. Use only with the v4 plate | ALICE, left side of the face |
| alice_face_plate_v4 (.3mf in `3D_printer_files/3mf`, .stl in `stl`) | ALICE's copper plate with seven real holes for #6-32 round head screws, already in print position | ALICE, left side of the face |
| alice_face_plate_fit_test_v3 (.3mf in `3D_printer_files/3mf`, .stl in `stl`) | Old, M2.5 size, do not print. Drilling guide for ALICE's face: thin plate with seven raised collars, 3.4 mm holes, already in print position. Print first, any color | ALICE, left side of the face |
| alice_face_plate_v3 (.3mf in `3D_printer_files/3mf`, .stl in `stl`) | Old, M2.5 size, do not print. ALICE's copper plate with seven real holes for M2.5 button head screws, same shape as v2, already in print position | ALICE, left side of the face |
| alice_face_plate_fit_test_v2 (.3mf in `3D_printer_files/3mf`, .stl in `stl`) | Thin plain copy of ALICE's copper plate (1 mm), already in print position. Print first, any color | ALICE, left side of the face |
| alice_face_plate_v2 (.3mf in `3D_printer_files/3mf`, .stl in `stl`) | ALICE's copper plate, 99 x 57 mm, 2 mm thick, seven bolt heads, no camera hole, already in print position. Print after the thin one fits | ALICE, left side of the face |
| alice_face_plate_fit_test_v1.stl | Old, for filament tests only. The curve was a guess | None |
| alice_face_plate_v1.stl | DO NOT PRINT. The curve was a guess. Replaced by v2 | None |
| astra_ear_trim_v1.stl | DO NOT PRINT. Wrong shape: it does not follow the copper arch Dr. O already put around the twins' ears | None. A new one is to follow the arch |

**Copper silk parts (Dr. O, 2026-12-22).** Dr. O chose copper silk PLA for ALICE's plate and for ears on the Astra line, especially the twins. 3D model: https://claude.ai/artifact/7qNsJqirLW2crDfm5F5CFa. Model source: `al-panel/3D_printer_files/scripts/copper_v1`.

- **ALICE's plate v2 (2026-12-23), measured from Dr. O's photos:** the outline and the curve, including the turn under the jaw, come from 18 of the photos, with the tape marks setting the size. By calculation the curve is good to about 1 mm (the tip by the ear is the least certain) and the size to about 2 mm over the length. The height of the raised paint edge was not measured; the plate leaves 0.9 mm behind the rim for it. Source: `al-panel/3D_printer_files/scripts/copper_v2`.
- **Print position:** the v2 files open standing on the jaw edge, on a built-in foot 0.3 mm thick. Do not rotate. After printing, cut the foot off along the jaw edge. Pictures: `al-panel/images/alice_face_plate_v2_on_bed.png` and `al-panel/images/alice_face_plate_fit_test_v2_on_bed.png`.
- **Settings:** 0.12 mm layers, outer wall 50 mm/s, supports OFF, brim OFF (the foot replaces it). Fit test: 2 walls, 100% infill. Copper plate: 4 walls, 40% infill. The .3mf files are meant to carry these, but they have not been opened in the Snapmaker software yet, so check them on screen. Printer, filament and temperatures are set by hand.
- **Twins' ears (Dr. O's side photos, 2026-12-22):** each ear sits inside a copper arch that joins the copper forehead line and runs down to the jaw. The arch is tape (Dr. O: "that is tape, and we did not have a 3d printer at the time"). The next ear piece is printed copper that follows the arch and takes the tape's place. **All of the Astra line has the same lines (Dr. O, 2026-12-22)**, so it is one design for Astra-9 Lite, Astra-9, Astrad, Astro and Astri, sized to each head. The straps and black strips that hold the back panel come right up to the back of the arch, so the piece must not go past the arch's outer edge there. Waiting on the arch's measurements.
- **Status (2026-12-23):** Dr. O printed `alice_face_plate_v2.stl` in copper silk on the Snapmaker U1: Generic PLA Silk profile, nozzle 220 C, 0.16 mm layers, supports OFF, about 10.7 g and about an hour. It came out clean. Held on ALICE's face by hand, the photos show it following the cheek and the turn under the jaw and covering the painted patch. A dark line shows along the cheek edge from the front; whether that is a gap or the patch's dark edge is not known yet. Looking along the edge with a light settles it. Not attached yet.
- **v3, real screws (Dr. O's idea, 2026-12-23), files made, not printed:** seven 3.0 mm holes with flat seats replace the printed bolt heads. Dr. O chose screws with washers and nuts. Order: screw head, copper plate, face, washer, nut. Dr. O measured the face as fiberglass, about 1/8 inch thick, and the back of the head is open, so the nuts go on from inside (Dr. O's photo; reach to the chin corner not tried yet).
- **v4 hardware, chosen and bought by Dr. O, 2026-12-24:** #6-32 x 1/2 inch brass slotted round head screws, with #6-32 nuts and #6 flat washers, seven of each. Drill the face 5/32 inch. The plate's holes are 4.1 mm and the flat seats are 7.2 mm wide, sized from supplier listings of standard #6 parts, not from her parts. Some holes moved up to 0.8 mm from v3, so the v3 guide does not match the v4 plate. Worked out, not tried: about 2.4 mm of screw shows past the nut. v4 was printed 2026-12-24 in ELEGOO copper silk PLA; all seven holes came out open. Still to do: try the screws in the holes and hold the plate on the face. During that print the printer stopped more than once with "Possible Spaghetti Defect Detected", code 0002-0532-0000-0002, with nothing wrong on the bed; Continue carries on. Dr. O sees it only with the copper. Cause not known.
- **v3 hardware (old):** M2.5 x 12 button head screws, M2.5 flat washers, M2.5 nuts or lock nuts, 1.5 mm hex key. Sizes of the heads, washers and nuts are typical figures, so compare them with the listing. Drill the face 1/8 inch (3.2 mm).
- **Before drilling:** the plate is checked for rocking and gaps first; ALICE off and unplugged; the camera ribbon and wires, which run down the plate side inside the head, taped to the other side; masking tape on the face so the paint does not chip; dust mask and safety glasses.
- **Finish:** Dr. O ages the plate to match the copper on ALICE's shoulders and hips. Paint before the screws go in.

- **Head-turn stack:** MG996R servo put in from the back opening, a deck epoxied in the torso neck, the servo plate hanging from the deck on two #6 bolts, the spinner through the swivel, the head disc on top.
- **Magnet-tab panels:** four tabs per panel, a head panel and a back panel per robot, so 8 tabs and 16 magnets (10x3 mm N48) per robot. Check that each pair attracts before gluing.
- **Three day schedule per robot:** Day 1 to 3. The "I stack" (LED, acrylic diffusion panel, standoffs) is part of the eye stage, and is skipped for A.L.I.C.E. and the Guardians.

#### Filament on hand (Dr. O's photos, 2026-12-24)

Boxes were read from their labels. Open spools were judged by color in the photos, so their type is not confirmed unless it says so.

| Boxed, 1 kg each | Count |
|---|---|
| Matte PLA, Mocha Brown (34092) | 3 |
| Matte PLA, Latte Brown (34088) | 2 |
| Matte PLA, Ivory White (34076) | 1 |
| Wood PLA, Oak (34056) | 3 |
| Wood PLA, Maple (34057) | 1 |
| SnapSpeed PLA, Caramel Brown (34126) | 2 |
| SnapSpeed PLA, Burgundy Red (34124) | 1 |
| SnapSpeed PLA, blue (label blurry) | 1 |
| PETG Translucent, Translucent White (34225) | 1 |

- **On the printer:** white and orange-gold on the left side, black (slot 3) and pink (slot 4) on the right side.
- **Open on the shelves:** copper silk (ELEGOO Silk PLA Copper), burgundy or plum, tan, cream, brown (partly used), green, clear, black (two), and one dark spool in a plastic bag.
- Only one copper silk spool is in the photos.
- **On order (Dr. O's Amazon screenshots, 2026-12-24), not here yet:** Polymaker PLA Pro Metallic Gold (arriving Monday), DEEPLEE PLA+ 2.0 Blue-Grey, PlastKyro Silk Gun Metal Gray PLA, ELEGOO PLA Metal Bronze, Colourbing Wood PLA+ (black in the picture). One spool of each is assumed; the screenshots do not show quantities.

### 1.5 Clothes: an ETL uniform (draft, Dr. O, 2026-11-12)

The bodies are mannequins, and Dr. O does all she can to make them not look like mannequins. Ordinary clothes turn them back into looking like mannequins. So the plan is something uniform-ish for all ETL bots:

- Khaki pants
- A black T-shirt
- The ETL logo

Draft only: which robots wear it, and how it fits the twins, the Guardians and the dogs, is not decided. The clothes already in the chapters (the twins' concept clothes and pajamas, the lab coats) are left as they are until Dr. O decides.

---

## Part 2. The kinds of robots ETL makes

**The Astra line** (Astra-9 Lite, Astra-9, Astrad, Astro and Astri) all look the same: champagne mist overall, with copper accents, and no hair or wig (Dr. O, 2026-11-12). The Astra line wears a black choker: it hides the neck cut, and it is where the camera is mounted.

| Kind | Host body | Robots | What it is |
|---|---|---|---|
| Bust | Head and bust | Astra-9 Lite (Elle) | A companion from the shoulders up, on a table. Eye rings, a neck that turns, every panel mode. |
| Full body companion | Adult mannequin | A.L.I.C.E., Astra-9, Astrad (Ted) | A life size robot that greets visitors, talks and turns to look at them. |
| Child | Child mannequin | Astro and Astri (the twins), five more 3-year-olds, the 10-year-old | A child robot in the children's friend mode, with smaller eye rings. |
| Guardian | Adult mannequin | Guardian F, Guardian M | Gloss black head, silver body, black uniform. One large camera lens in the center of the face and a red LED strip mouth that sweeps while it speaks. |
| Dog | Dog mannequin | Biscuit, Reggie, Mochi | A dog robot with a tail wag and touch. |
| Holopod | _Dr. O to fill in_ | Lumvivo | The hologram box. It takes part in the fireside chat as whichever character it is showing. |

---

## Part 3. The robots

Every chapter has the same parts: who the robot is, the host body, what makes it different, where the build stands, what is still open, and the bench log sections for it.

### Chapter 1. Astra-9 Lite (Elle, AL)

- **Who:** Astra-9 Lite, called Elle. Champagne mist with copper accents, no hair or wig.
- **Host body:** head and bust, with a Raspberry Pi 4.
- **What makes her different:** eye rings that pulse, a neck that turns, all of the panel's modes (including Guardian mode). Voice from Azure first when set up, ElevenLabs if not. Mechanical sounds around her speech (Dr. O, 2026-10-30).
- **Status:** built and working.
- **Bench log sections:** Camera for Astra Lite (2026-10-23); Registered voices for Elle (2026-10-23); Astra Lite: the two 470 ohm resistors; Astra Lite repair: facts so far; Astra Lite: where the head and bust and the Pi 4 were bought (2026-10-25); Astra Lite (AL): audio pigtail cable (2026-10-28).

### Chapter 2. A.L.I.C.E.

- **Who:** A.L.I.C.E. (Alice). She is a cyborg, and she is not part of the Astra line (Dr. O, 2026-12-22), so her copper plate and the Astra line's ears are separate designs. Her copper is a metal plate fitted onto her face, not skin torn back (Dr. O, 2026-12-22). Aged bronze legs, gunmetal arms, matte black suit, metal-looking joints.
- **Host body:** full body posable mannequin (RoxyDisplay FFXF), a plastic head, a Raspberry Pi 5 (8GB).
- **What makes her different:** a camera in her eye (Dr. O, 2026-12-22: "alice has an eye camera not cheek") and a HuskyLens (faces, objects, colors, tags, tracking); she holds a pose; a motion sensor hello (HC-SR501); a soft breath before she speaks; her voice is ElevenLabs only. No eye rings: moving eyes on the Will Cogley EyeMech 3.2 (six MG90S servos, a PCA9685 over I2C from the Pi, 5 V 3 A, 27 mm eyeballs, to be confirmed). The Cogley license is non-commercial; check it before any commercial use.
- **Status:** in progress (Dr. O's 10-day build). The photo guide covers the bench build through the finished bench.
- **Open:** dry fit; moving eyes are on hold (see the eye mechanism section below, 2026-11-12); the hand.
- **Bench log sections:** every section that starts "ALICE" from 2026-10-25 to 2026-10-30, plus ALICE's hand; ALICE's joints and worn metal look; ALICE and the HuskyLens; HuskyLens and the head, aimed together; ALICE's moving eyes; Which wire for what; Standoffs: M2.5, not M3.

#### A.L.I.C.E. eye mechanism (Dr. O, 2026-11-12)

What was done and seen, and what is still open. Nothing here is a guess about cause.

- **Printed:** the eye mechanism parts, in black PLA on the Snapmaker U1: a flat base tray, eyelid and linkage arms, bracket frames, two black cups, and a black ball with a hole in the top. The parts were laid out and photographed. Which part is which has not been matched to the assembly document yet.
- **Base:** the trimmed base is 80 mm wide, 95 mm front to back and about 16 mm tall (measured from the file). It was started on the printer on 2026-11-11.
- **Space in her head:** 75 mm left to right and 72 mm front to back (measured by Dr. O). The first 80 by 95 mm base was 5 mm too wide and 23 mm too deep for that space. Dr. O then reprinted the main base to fit ALICE's head (its size was not written down; measure it and record it here).
- **Black ball:** the hole in the top has to be opened up. Open it by hand with a drill bit about the size of the metal stem, turned slowly with no drill motor, and stop when the stem drops in with a hair of play. Do not punch it, because printed PLA cracks.
- **27 mm glass eyes:** the glass eye does not go into the black cup. It rests on the rim, because the cup opening is narrower than the widest part of the eye. The cup's inside width has not been measured, so the cause of the mismatch is not known. The cup is sized for a smaller eyeball.
- **What settles it:** print the fit test, `al-panel/eyes/alice_eye_holder_v1_fit_test_3cups.stl` (three cups, 27.4, 27.8 and 28.2 mm inside, with one, two and three notches on the rim). Press the real eye into each, back first. The cup it drops into with a hair of play is the size the holder is built around. Not printed yet. The first-draft holder in `al-panel/eyes` is also untried on a real eye.
- **Fit test result (2026-11-12):** Dr. O pressed the glass eye into the three cups. The one-notch cup (27.4 mm inside) holds it with a slight resistance. The other two do not hold it. So 27.4 mm is the size for the glass eye. With the eye in the red 27.4 mm cup, a top eyelid sits over the eye with no big gap visible from the front. The bottom lid and the lids closing have not been checked.
- **Assembly so far:** Dr. O labeled the printed parts A to R with a marker. Matched to Cogley's drawings (best match, not confirmed): I is the bar the first servo sits in, C is the arched frame that clips over that servo, D is the long bar that goes on the servo horn loosely, E to H are the four hooked pieces (two pivot holders, two outer eyelid pivots), K to N are the four eyelids, J and O to Q are the servo clips, A and B are the circuit board frames, R is the base. Steps one to four were done: the servo in I, C clipped over it, the pivot holders on, D on the horn.
- **Broken part C:** pressing the pivot holder legs into the base broke one arm off part C, at the hinge. Which slots on the base the legs go into was a guess from a photo, and it is not confirmed. C has to be reprinted, and it is the piece the eye hangs from. Do not press the legs in with force. If they do not go in by hand, stop.
- **How Cogley's eyes attach (seen in his assembly video, 2026-11-12):** his eyes are hollow, and curled arrow-shaped tips on the ends of the mechanism's pieces clip into the hollow. Dr. O says pieces D and I are the two pieces the eyes clip into. The 27 mm glass eyes are solid with a metal stem on the back, so the arrow tips have nothing to grip. A new holder would have to be designed and tested. It was not made.
- **Eye spacing:** a straight ruler across ALICE's face reads about 64 mm between the centers of her painted eyes (the true number may be a few millimeters more, 64 to 68 mm, because the ruler was in front of the eyes). Cogley's two eye positions are about 75 mm apart, read from his file. The first tape-measure number of 77 mm was wrong, because the tape followed the curve of her face.
- **Stems:** the glass eyes have a stem about 1.5 to 2 cm long, estimated from photos. Mounting the cups flat on the front of her face would leave the eyes standing well out from it. Mounting behind her face needs eye openings cut, about 28 to 30 mm, which cannot be undone.
- **Decision (2026-11-12):** moving eyes are on hold. ALICE keeps her painted eyes for now. Dr. O is returning the 27 mm glass eyes to Tech-Optics. Their policy is 15 days from delivery and the eyes were delivered on 2026-11-02, so the last day to ask for a return is 2026-11-17. A return email was drafted, and whether it was sent is not recorded here. Nothing was glued, cut or marked on the eyes. The fixed-eyes option (cups glued in, joined by one holder) was described but not made.
- **Printed Cogley parts:** they stay in a box and are not wasted. Moving eyes can be built later with eyes made for his mechanism (his own or printed hollow ones). Part C still has to be reprinted first.
- **License:** the EyeMech files are by Will Cogley and are licensed non-commercial. The trimmed base is derived from them and is kept on the local computer only, never committed. Commercial use needs his permission first (enquiries@willcogley.com).

#### A.L.I.C.E. sound level (Dr. O, 2026-11-13)

ALICE was too quiet to be heard if she were in her body, with the amp's knob all the way up and the panel volume at 100.

- **What was found:** her sound chip is card 2, `wm8960soundcard`. It has two volume controls. `Headphone` is the one the panel moves, and it was already at its maximum (127 of 127, +6 dB). `Playback` was at 214 of 255, which is -20.5 dB, and nothing in the panel ever changes it.
- **What fixed it:** `amixer -c 2 sset Playback 235` (-10 dB). With the amp's knob all the way up, Dr. O said she was "loud and clear", and the amp's chip was not warm after she spoke. Higher steps (245, 255) were not tried. They would be louder but could crackle and run the amp hotter.
- **Keeping it:** the command was live only. To store it, run `sudo alsactl store` on the Pi. It was given to Dr. O, and whether she ran it is not recorded here. It is not known yet whether 235 survives a reboot.
- **Not changed:** no file on the Pi or in this repository was changed, and the panel's own volume code still moves only `Headphone`.
- **Before this:** the audio cable between the HAT's headphone jack and the amp had come out of the amp when it was replaced, and she was silent until it was plugged back in.

### Chapter 3. Astra-9

- **Who:** Astra-9, the 9th of her line, the elder guide: calm, steady, unhurried. Champagne mist with copper accents, no hair or wig. White lab coat and dress.
- **Host body:** full body, Raspberry Pi 5.
- **What makes her different:** a neck on a lazy Susan bearing, the head moves when she talks, eye rings that pulse (16-bit eye stack), a collar, a camera (no HuskyLens), mechanical sounds around her speech. She turns slowly toward a visitor. The Astra adapter (`astra_adapter.stl`, 3/8 in post, fully threaded 3/8 x 1 bolt). Idea Dr. O liked, not built: a ring of nine small lights on her chest, one for each robot.
- **Status:** built.
- **Open:** post thread size; post length and horn-to-swivel gap; where the camera sits and which camera.
- **Bench log sections:** The nine robots; Sounds around her speech; Who Astra 9 and Ted are toward each other; Build book update.

### Chapter 4. Astrad (Ted)

- **Who:** Astrad, called Ted, Astra's curious companion. Champagne mist with copper accents, no hair or wig. White lab coat and khakis.
- **Host body:** full body, Raspberry Pi 5.
- **What makes him different:** a neck on a lazy Susan bearing, the head moves when he talks, eye rings that pulse (16-bit eye stack), a collar, a camera (no HuskyLens), mechanical sounds around his speech. He turns faster than Astra. The Ted adapter (`ted_adapter.stl`, 1/4 in post). Ideas Dr. O liked, not bought: a 4 microphone array to hear which way a sound comes from, and a small servo to tilt his head.
- **Status:** built.
- **Open:** post thread size; post length and horn-to-swivel gap; where the camera sits and which camera.
- **Bench log sections:** The nine robots; Sounds around her speech; Who Astra 9 and Ted are toward each other; Build book update.

### Chapter 5. Astro and Astri (the twins)

The twins are built the same way. **The one build difference: if female (Astri), add rosy cheeks.** Astri is also dressed as a girl.

- **Who:** three years old. Their mother is Astra and their father is Astrad. Astro, called Teddy, carries a teddy bear named TB and asks people to play a game (peekaboo, I spy, Simon says, or hide and seek with TB; Dr. O, 2026-11-20: checkers and chess are too hard for three year olds) or to read a story to TB. Astri likes dolls and tea parties and holds a baby doll by the hand.
- **Look:** the Astra line look, champagne mist with copper accents, no hair or wig. Astri adds rosy cheeks.
- **Eyes, Dr. O, 2026-12-25: they light up, blue for Astro and pink for Astri.** The green in the original plan below was not used.
- **Dr. O's original plan for their clothes (concept pictures: `al-panel/images/astri-concept-clothes_v1.png` and `al-panel/images/astro-concept-clothes_v1.png`):** both champagne finish, green eyes, a black choker and a round sensor on the chest (the motion detector, Dr. O, 2026-11-18), standing on a metal stand base. Astri: rosy cheeks, a lavender dress with a white Peter Pan collar, a small pink bow and a maroon "ETL" on the chest, bare feet, a baby doll held by the hand. Astro: a gray T-shirt with a maroon "ETL", khaki shorts, bare feet, a teddy bear held by the paw.
- **What Dr. O bought them (photo: `al-panel/images/twins-accessories_v1.png`, 2026-11-12):** Astro, blue striped monster pajamas and his teddy bear, TB. Astri, pink lamb pajamas and her baby doll. A tablet.
- **Planned:** a toddler backpack for each twin, to carry the teddy bear or the doll, the tablet and a blanket, so Dr. O does not have to carry them. Not bought yet.
- **Host body:** child mannequins.
- **Eyes:** 12-bit eye stack, two WS2812 rings of 12 lights each (24 in all). On each twin's Pi, a file `eye_leds` containing `24`.
- **Astro, decided by Dr. O, 2026-11-20: no more eye stack either.** His rings come out; his eyes are to be the same as Astri's (cabochons, a diffuser, one light each from the BTF strip, on his round board).
- **Astri, decided by Dr. O, 2026-11-19: no more eye stack.** Her rings ran very hot and her 5V supply smoked twice at the green screw terminal while they were connected (Dr. O's view is that the eye stack caused it; not confirmed by a meter test). Her eyes are to be clear glass cabochons over a diffuser, lit by one light each from a cut piece of the BTF WS2812B 5V strip, on the round Waveshare board in her head. **2026-11-20: the round board program (`al-panel/head`) ran on the board and Astri talked** (Dr. O: "omg, she is sooo perfect!"). The eyes and the head itself are still to be built.
- **Voice:** Astro, ElevenLabs. Astri, Azure (en-US-AnaNeural).
- **Status:** eye rings wired (2026-11-07), not yet tested on a Pi. Test the rings before anything is glued into the head.
- **Open:** neck-piece removal steps for child mannequins (waiting on photos).
- **Bench log sections:** Astro and Astri: eye rings (2026-11-07); Build book update.

### Chapter 6. Five more 3-year-olds

- **Who:** _Dr. O to fill in: names, and who each one is._
- **Host body:** child mannequins, the same as the twins.
- **Build:** the twins' chapter applies (12-bit eye stack, head-turn stack, magnet-tab panels); if female, add rosy cheeks.
- **Status:** Dr. O has all five, still in the box, not built (2026-11-12). The magnet tab count of 40 covers 5 robots; Dr. O's note says to order a second pack of magnets (10x3 mm, 60 pcs) for the 5 to 6 child mannequins to come.
- **Open:** neck-piece removal steps for child mannequins (waiting on photos).

### Chapter 7. The 10-year-old

- **Who:** _Dr. O to fill in: name and who this robot is._
- **Host body:** child mannequin.
- **Status:** Dr. O has the body; not put together yet (2026-11-12).
- **Open:** neck-piece removal steps for child mannequins (waiting on photos).

### Chapter 8. Guardian F

- **Who:** a Guardian. Gloss black head and neck, silver/chrome body, black uniform with an ETL patch.
- **What makes her different:** one large camera lens in the center of her face, a red LED strip mouth that sweeps while she speaks. No eyes and no eye stack. Idea Dr. O liked, not bought: a badge reader (NFC) so guests tap a badge and she greets them by name.
- **Status:** being built (2026-11-29).

#### The mouth (2026-11-29)

![Schematic of Guardian F's mouth: the layers behind the slit and the three wires](images/guardian-f-mouth-schematic_v1.png)

![Guardian F's mouth carrier: five lights on a clear sheet, the diffuser film on four standoffs](images/guardian-f-mouth-carrier_v1.jpg)

_The photo is the first try, with glued standoffs. They did not hold; use screws, as in step 4._

The mouth is a curved slit cut in the head, with no printed frame around it. Behind it, from the outside in: dark car window film, frosted diffuser film, an air gap, then the lights. The dark film makes the mouth read as plain black when it is off.

1. Cut five lights from a 60 per meter WS2812B strip, from the end that already has its wires.
2. Extend the three wires with solder seal sleeves, staggered. Green is data, red is 5V, and the strip's white ground wire is extended in black.
3. Data goes through a 470 ohm resistor to the yellow wire in the HAT's GP12 socket (GPIO12). The white wire in that socket belongs to the motion sensor and stays as it is. Red goes to 5V and black to ground.
4. Make four screw holes near the corners of a strip of clear acrylic, and screw a nylon standoff on at each one. Snug only, since both can crack or strip. Do not glue them: glue did not hold the standoffs (2026-11-29).
5. Lay the lights flat between the standoffs, facing up toward the diffuser, with the third light in the middle.
6. Punch four holes in the diffuser film a little small, frosted side away from the lights. Slide it down the standoffs and stop where the dots blend into one bar, judged behind the dark film with the lights on.
7. On her Pi, in `~/al_panel`, the file `eye_leds` holds `0` and `strip_leds` holds `5`. She then glows red: a slow dim sweep when quiet, brighter and faster while she talks.

Not yet done when this was written: the final film height, and fitting the carrier inside the head.

### Chapter 9. Guardian M

- **Who:** a Guardian. Gloss black head and neck, silver/chrome body, black uniform with an ETL patch.
- **What makes him different:** one large camera lens in the center of his face, a red LED strip mouth that sweeps while he speaks. Idea Dr. O liked, not bought: a small receipt printer that prints a pass or card for each visitor.
- **Status:** planned.

### Chapter 10. Biscuit

- **Who:** a yellow Labrador, female, the consummate storyteller. She can make a leaf become a saga.
- **Host body:** Sunraymascota fiberglass dog mannequin.
- **What makes her different:** tail wag and touch. Idea Dr. O liked, not built: ears that perk up when her name is said.
- **Her move, decided by Dr. O, 2026-12-24: the paw.** One front leg lifts from the shoulder, and she uses it while she tells her stories. To plan for: she stands on three legs while it is up, so her weight has to sit over the other three.
- **Signature metal: gunmetal (Dr. O, 2026-12-25).** One metal for the whole dog: shield, straps, leg joints and reader ring.
- **Voice, Dr. O, 2026-12-24:** a southern drawl, and she calls people "sweet pea". She makes a falling leaf a drama.
- **Status:** planned, full size, one of the next two after Reggie. Nothing drawn yet.
- **Bench log sections:** The dogs: touch and tail (2026-10-24).

### Chapter 11. Reggie

- **Who:** a beagle, super hyped and very happy to see humans. "HI HI HI... BEST part of my day is seeing YOU!!!"
- **Host body:** Sunraymascota fiberglass dog mannequin.
- **What makes him different:** tail wag and touch. Idea Dr. O liked, not built: an air quality chip so he sniffs the air and reports on it.
- **Status, 2027-01-01: his parts are printed and he is being put together.** All four legs are on, the tail motor and its copper joint are in, and the heart shield is on. Still to do: the neck motor, the pocket for the round board, the full test, joining the front, the copper bands and paint. January 1, 2027 is his born day (Dr. O).

#### How to build him again: the current guide (2027-01-01)

**Start here.** This is the up to date print list, screw list and steps. Where anything older in this chapter or in Part 4 disagrees, this guide wins. Steps not done on the bench yet say **Not tried yet**. Print parts 1 to 27 (and 31), then build in this order: legs, tail, rear to middle, neck, chest, wiring test, front, copper, paint. The record of the first build, with photos, is in Dr. O's lab notebook, Entries 274 and 275.

##### 1. Print list

Folder on Dr. O's computer: `Reggie_body_pieces_v2/REGGIE_PRINT_SET_v1_2027-01-01`. The files are not in this repository. Use only that folder. These numbers replace all older Reggie file numbers.

| No. | Part | Color | Made from |
| --- | --- | --- | --- |
| 1 | Head, with the mouth painted pink | Black, tan, brown, pink | Head, pink mouth, 97 percent. Corrected file, not printed yet |
| 2 | Neck | Black, oak, brown | Neck v2 |
| 3 | Front torso | Black, oak, brown | Front torso v13 |
| 4 | Middle torso | Black, oak, brown | Middle torso v5, the stronger one |
| 5 | Rear torso | Black, oak, brown | Rear torso v5 |
| 6 | Left front leg | Black, oak, brown, copper | v6 |
| 7 | Right front leg | Black, oak, brown, copper | v6 |
| 8 | Left front paw | Black, oak, brown | v3 |
| 9 | Right front paw | Black, oak, brown | v7, a true right paw, no reader hole |
| 10 | Left rear leg | Black, oak, brown | v2 |
| 11 | Right rear leg | Black, oak, brown | v2 |
| 12 | Tail | Black, oak, brown | v2 |
| 13 | Inside rings, front: one large, two small | Any | v7 |
| 14 | Inside rings, rear: one large, two small | Any | v7 |
| 15 | Bands: front seam and both rear legs | Copper | v1 |
| 16 | Band: rear seam | Copper | v1 |
| 17 | Bands: both front legs | Copper | Corrected screw holes |
| 18 | Heart shield | Copper | v4 |
| 19 | Heart | White PETG | v4 |
| 20 | Tail joint, all nine pieces | Copper | First joint, with the roomier clamp and the long guide put in |
| 21 | Belly hatch | Copper and black | Circuit design |
| 22 | Neck lock ring | Any | v1, without the switch test tile |
| 23 | Black neck plate, head disc, four clamps, spinner | Any | v3 |
| 24 | Motor cross plate | Any | Fixed version |
| 25 | Round board pocket | Any | v1 with a wider wire slot. New file, not printed yet |
| 26 | Charging plate | Copper | v1, plate only |
| 27 | Charger collar | Any | v3 |
| 28 | Bowl, REGGIE | Green, white name | v5 |
| 29 | Birthday cake | Yellow, white, green, pink | Party v1. Not printed yet |
| 30 | Birthday cake box | One color | v1. Label: Birthday_Cake_box_labels_v3_green_layer |
| 31 | Name tag: REGGIE and a heart, born day on the back | Copper, black letters | v1. New file, not printed yet. Change the date for the next dog |

**Left out on purpose:** the first tail clamp, the short tail guide, the left paw that was named right, the first head disc and spinner, the round board tray, the cage with a lid, the first charger clamp, and all test pieces.

**Middle torso:** the first Reggie has version 4. The next one gets version 5, which has more solid edges (Dr. O, 2027-01-01). Its front edge has a different shape, so try the inside ring and the copper bands on it dry before gluing.

**Printing notes**

- Torsos: give the supports their own brim. Without it, they let go.
- Tail joint ball: print it with supports off, or support sticks in its slots.
- Head: it is hollow, so do not use Lightning infill.
- Clear all support out of the paws, the neck groove and the clamp pocket before fitting.

##### 2. Screws, nuts and glue

Counts are for one Reggie. Lengths for the neck come from the part files. The M3 x 30 has not been tried yet.

| Size | Count | Where |
| --- | --- | --- |
| M3 x 10 | 19 | Neck ring 5, paws 4, belly hatch 6, tail guide 2, spinner 2 |
| M3 x 12 | 9 | Heart shield 4, tail disc 3, tail clamp 2 |
| M3 x 16 | 14 | Tail plate 4, black neck plate 4, neck motor 4, charging plate 2 |
| M3 x 16 or M3 x 20 | 34 | Copper bands on the seams and rear legs. Try both lengths first |
| M3 x 20 | 16 | Copper bands on the front legs |
| M3 x 30 | 6 | Cross plate to the posts 2, head clamps 4 |
| #6-32 x 1/2 inch, with nuts | 8 | Lazy Susan, 4 below and 4 above |
| M3 plain nuts | 4 | Heart shield |
| M3 lock nuts | 1 for each other M3 screw | Not needed for the belly hatch or the spinner |
| M3 washers | 6 | Neck motor 4, cross plate 2 |

- No M4 screws are used in the final design.
- On the first Reggie, a self-tapping screw held the paw, because a lock nut would not go in.
- Glue: J-B Weld Plastic Bonder. The label says it sets in 6 minutes and cures in 1 hour. No hot glue.

##### 3. Other parts

- Round board with its own battery and memory card
- MG90S motor for the tail and MG995 motor for the neck
- 4 AA battery pack with a 3 amp fuse in its red wire
- Round rocker switch, 15 mm
- Lazy Susan, 3 inch
- Flat USB-C extension cord
- Strap of faux leather to pull the round board out
- Wire and two servo extension leads
- Buckle collar that adjusts from 17 to 20 inches, no more than 1 inch wide. Sized from the neck file, not bought or tried yet

##### 4. Assembly

**Rule:** every motor must stay reachable after the body is closed.

###### Step 1. Test before building

1. Load Reggie's program on the round board and check that he answers to his name.
2. Wire both motors on the bench and run them.
3. Hold every joint together dry, with no glue.

###### Step 2. Inside rings

1. Glue the two large rings into the middle torso, one at each end. Keep glue off the half that sticks out.
2. Glue the two small rear rings into the rear torso.
3. Glue the two small front rings into the front legs.

###### Step 3. Paws and legs

1. Put the left paw on the left front leg and the right paw on the right. Screw each from the back.
2. Slide each copper leg band onto its leg before the leg goes on the body.
3. Glue on the two rear legs.
4. Glue on the two front legs after the charging slot is cut (Step 7).

###### Step 4. Tail

1. Glue the four nut holders inside the rear torso. They cannot go in after the torsos are joined.
2. Stand the small motor in the slot of the inside shelf, shaft up.
3. Build the joint: guide, ball, disc, then clamp the tail. The guide's long legs hold the motor down, so no glue is needed.
4. Screw the copper plate to the body.
5. Run the tail. It should swing 12 degrees to each side and touch nothing.

###### Step 5. Rear torso to middle torso

1. Pull the tail wires through to the front.
2. Glue the rear torso to the middle torso.

###### Step 6. Neck

1. Clean all strings out of the groove in the neck.
2. Screw the lock ring to the top of the front torso with five M3 x 10 screws and lock nuts.
3. Put the black plate with the **big round hole** into the neck, its two posts pointing **down**. Four M3 x 16.
4. Screw the lazy Susan onto that plate. Four #6-32 x 1/2, heads inside the lazy Susan.
5. Put the disc with the **small square hole** on top, its four posts pointing **up**. Turn the lazy Susan's top half an eighth of a turn and drive four #6-32 x 1/2 from below.
6. Put the four clamps on the disc with M3 x 30 from below and turn them inward. Set the head on, swing the clamps out over the ledge inside the head, and tighten. **Not tried yet.**
7. Screw the neck motor to the cream cross plate: four M3 x 16, washers and lock nuts. Screw the spinner to the motor's arm.
8. Put the motor in from below. The square post goes into the square hole, and its cut corner lines up with the cut corner. Two M3 x 30, washers and lock nuts hold the cross plate to the posts. **Not tried yet.**
9. Set the neck on the chest and turn it about 30 degrees clockwise, seen from above, until it clicks.

**To reach the motor later:** twist the neck off, undo the two nuts on the cross plate, and the motor comes out of the bottom.

###### Step 7. Switch and charger

1. Join two red wires to the switch (Dr. O soldered these on this Reggie; the kits stay no soldering), cover the joints, and snap the switch into the left shoulder blade.
2. Cut the charging slot in the left shoulder.
3. Lock the cord into the collar, set the collar behind the wall, and screw the copper plate to it with two M3 x 16. **The collar has not been confirmed on the bench.**

###### Step 8. Round board pocket

1. Drop the heart shield's nuts into their slots.
2. Slide the pocket into the front torso from the belly end, onto its base. Do not glue it yet.
3. Put the strap around the board and slide the board in from the chest. The wire plugs go through the wide slot in the back of the pocket.

###### Step 9. Wiring

| Wire | Goes to |
| --- | --- |
| Battery pack red, after the 3 amp fuse | One side of the switch |
| Other side of the switch | Red of the tail motor and red of the neck motor |
| Battery pack black | Brown of both motors, and one wire to the board's ground |
| Tail motor orange | Board pin IO6 |
| Neck motor orange | Board pin IO5 |

**Important:** nothing red ever goes to the round board. Leave its 5V and 3V3 pins empty.

###### Step 10. Full test, before any more glue

**Not tried yet on the closed body.**

1. He answers, the heart beats, the tail wags and the head turns.
2. The neck motor clears the pocket all the way around.
3. The board slides in and out with its wires on.
4. The charging cord charges the board.

###### Step 11. Close him up

**Not tried yet.**

1. Glue the pocket to its base with four small dabs.
2. Glue the front torso to the middle torso.
3. Put in the white heart, then the copper shield, with four M3 x 12. Never glue the shield. It is the way in to the board.
4. Put on the belly hatch. The battery pack comes out there.

###### Step 12. Finish

**Not tried yet.**

1. Fasten the copper bands over the seams and leg joints. Drill through each band with a 1/8 inch bit.
2. Paint the tongue where it lacks pink. A head printed from part 1 should not need this.
3. Load a clean program for a new owner, with no one else's Wi-Fi, keys or private notes on the board.

##### 5. Open items

- [ ] Try the inside ring and copper bands on middle torso version 5.
- [ ] Measure the wire plugs against the new slot in part 25.
- [ ] Try the two M3 x 30 screws and check that the neck motor clears the pocket.
- [ ] Count the lengths used in the copper bands.
- [ ] Take out each "Not tried yet" as the step is done.

#### Design history (older notes, kept as a record)

- **Status, 2026-12-24: being printed.** Dr. O's own design, modeled on the real Reggie (black and tan, one ear up and one down) and printed in his colors. It takes the place of the mannequin body above. His head is printed. The body pieces still to print are in `Desktop\DESKTOP\Reggie_body_pieces_v2` on Dr. O's computer. They are not in this repository.
- **Decided in earlier sessions (from those sessions' notes, 2026-12-09 to 12-16):** the servos run on 4 AA NiMH cells in a holder with a switch and a 3 A inline fuse, and the head board keeps its own battery; the hatch moved from the back to the belly; a speaker grille on the chest about 100 mm below the chin; a soft foam collar over the neck gap; the head turns and the tail wags.
- **Open, from the same notes:** the gap in the chin, the on/off switch, the charge port opening, a check of the pieces in the slicer, a test fit, the voice, neck and tail tested together, and battery safety around children. He is the prototype and Dr. O has said he is not ready to go to anyone.
  - **Heat, seen by Dr. O, 2026-12-25:** the round boards are never hot in use. Reggie's will be more closed in, so feel the case once, the first time he is closed up and running for a while.
- **Heart hatch on his chest (Dr. O's design and look, 2026-12-25), files made, not printed or test fitted:** a small riveted metal shield with a small white heart in it. The shield is the door to the hatch that holds the round board, like the one Dr. O made for the dalmatian plushie. The board stands behind it on its speaker end, so its red band faces the heart, and it comes out the front with the shield off.
  - **Print these three together, from Dr. O's `Reggie_body_pieces_v2` folder:** `7_Reggie_body_torso_1_front_heart_door_black_inside_v11` (front), `8_Reggie_heart_shield_metal_v4` (shield) and `9_Reggie_heart_insert_white_PETG_and_4_screw_rings_v4` (heart sheet and four rings). The shield and the heart sheet are also in `3D_printer_files/3mf`, and the scripts are in `3D_printer_files/scripts`.
  - **Do not print:** the v5, v6, v7, v8 or v9 front, heart doors v1 to v3, or heart sheets v1 to v3. In v9 a steel nut can slide out when the shield is off, and a loose nut is a choking hazard; v10 is redrawn so the nuts are meant to stay in. In v6 to v8 the board points the wrong side at the heart: its lights are on the back of its circuit board and shine out sideways through the band. None of the old doors or sheets fit v10. The v4 shield and v4 heart sheet do.
  - **Sizes:** shield 89 x 66 x 3 mm (3 1/2 x 2 5/8 x 1/8 inch), heart 32 mm wide (1 1/4 inch). The way in behind it is cut to the board's own outline, 62 x 50 mm, so this is about as small as a shield can be that hides the way in and its screws.
  - **Color:** the shield is a one color file, so each dog can have its own metal filament (Dr. O's idea). Reggie's is copper (Dr. O, 2026-12-25, in place of bronze).
  - **Printing:** the shield prints face down, no supports, 6 walls, 100% infill, metal color PLA. The heart sheet prints flat, 6 walls, 100% infill, white translucent PETG. His black is Snapmaker PLA Matte, as set in Orca.
  - **Hardware:** four M3 x 12 mm screws in a copper or bronze color with a round head, to match his copper, and four steel M3 hex nuts. The heads sit in round pockets and look like four more rivets. The other rivets are part of the shield. One hook and loop strap, 10 mm wide (3/8 inch) and about 12 inches (300 mm) long. No zip ties: nobody should have to cut a tie next to a battery. No soldering and no glue.
  - **Nuts first, before the front is joined to the rest of him:** each slot opens at the top, so with him standing the nut is meant to stay down in it. Push each nut down its slot, flat side against the slot's wall, past two small bumps until it stops under the screw hole. Use the tip of a screwdriver, because the bumps are meant to be tight. The two upper slots are reached from inside the chest, the two lower ones through the opening. Then turn the front upside down and shake it. If any nut comes out, or slides in with no push at all, stop: do not use that front.
  - **Putting it together:** lay the strap through the holder, under where the board will sit, before the board goes in. Hold the board upright, speaker down, USB port facing out the front, and pass it straight in about 15 mm high, then lower it into its holder. Close the strap over the top of the board, behind the USB port and buttons, snug and not tight, because the battery is inside. Lay the heart sheet in its pocket, put the shield over it, and drive the four screws. The two lower screws go through the heart sheet too. A white ring on each screw from behind keeps the screws in the shield when it is off.
  - **First long run:** an adult stays with him, takes the shield off every 15 minutes or so, and feels the board's case. Warm is expected. If it is too hot to keep a hand on, switch it off and leave it off.
  - **Charging:** take the shield off first. The USB port faces the front, so a straight plug should go in, and the switch and buttons can be reached there. An adult awake in the room, on a hard surface, never overnight, never in a hot car. Stop if the case swells, smells or gets too hot to hold. Count four nuts back in before the shield goes on.
  - **Sound and air:** the speaker faces down, right above the 45 holes low on his chest. The holes above the old door are gone, so no hole shows around the shield and air moves only through the low holes and inside his body. How warm the board gets in there has not been measured.
  - **Still to check on the real parts:** the fit, how bright and how even the red is through 3 mm of white PETG, how warm the board runs, and that the neck servo clears the board.
- **Signature metal: copper (Dr. O, 2026-12-25).** One metal for the whole dog: his heart shield, straps, leg joints and reader ring all follow it. Dr. O's reason: he is mostly black, so gunmetal would read as black and blend in. Print files say "metal", not a color.
- **Metal leg hardware (look approved by Dr. O, 2026-12-25), for show, does not move:** a ribbed barrel across the front of the leg and a round bolted disc on its outer side, right at the top of the leg where it meets the body. A slim arm runs up from that disc to a second disc on the body. Nothing metal lower down except the ring around the reader. The barrel and disc are drawn as part of the new front legs (see Reggie's two new front legs, in Part 4). The arm and upper disc belong on the body and are not in any print file yet.
- **On/off switch: settled 2026-12-26, one round rocker on his left shoulder blade, see "One switch, and only one" below.** The older note follows. **On/off switch, Dr. O, 2026-12-25:** one switch that shuts off both the motor batteries and the head board, the way the twins have it. The spot below the collar, chosen 2026-12-24, was dropped the same day because the structure leaves a hole in his chin. The new spot is not decided. One switch for both needs two separate sides, one for each battery: the TWTADE 6 pin toggle is that kind, a 2 pin rocker is not. The switch built into the AA holder cuts the motors only. How the twins' switch is wired is not written down here; a photo of it would settle it.
- **Already printed (Dr. O's `printed` folder, 2026-12-24):** four legs, tail, tail arm, middle body with the belly hatch, belly hatch covers (`v2` and `Reggie2 ... v5`), an earlier front body, and the first joining pieces (`splice`, v4). Dr. O's photo that evening shows the four legs, tail, head and middle, and no front, so the front still has to be printed. Dr. O says the light colored joining rings in the photo are new prints that fit and the old ones were thrown out. The fit was with the middle; they have not been tried in the new rear or front.
- **Two Reggies (Dr. O, 2026-12-25):** the body being printed now is finished as the less robotic Reggie, with SOME robotic pieces, and goes to a new home. Dr. O's own Reggie is a new, more robotic print made from the new Meshy model (`Reggie_robot_v1.glb`). That dog: front v10 with the copper heart shield v4 and glowing heart v4, and the front legs with the strong tops and copper joints (`reggie_front_legs_v2`), the right foot as drawn and the plain left foot with no reader (`5_Reggie_front_left_foot_plain_v1`, drawn, not printed). No straps, shoulder arms or paw reader; those are for Dr. O's own Reggie. The cut plan for Dr. O's own Reggie is below, under "cut plan, version 1".
- **Gaps in the joining edges, found by Dr. O on the printed rear, 2026-12-26:** in the first 7 to 8 mm of the rear v5 and the front v10, where the joining ring sits, the fur skin and the liner behind it do not meet, so the wall holds empty pockets behind skins thinner than one printed line. Front **v11** has those pockets filled solid; the fur, colors, heart door and ring socket are meant to be the same (`scripts/reggie_fill_edge.py`). Checked by slicing the shape on the computer; not printed yet. The printed rear is to be filled from the inside by hand. The inside supports of the rear also came loose during the print; the cause is not known. The middle, already printed, has thin spots in both edges too.
- **New middle torso, file 15 (Dr. O, 2026-12-26):** Dr. O looked at three amounts of oak and picked C, the most. `15_Reggie_middle_most_oak_v5.3mf` is black, oak and brown, no cream, both ends black and brown like pieces 1 and 3. The front edge was thin, broken in places and had loose flakes inside; it is now one wall, least about 1.2 mm on the slices checked. The outside rises smoothly over the last 1 1/2 inches toward the front, at most about 5 mm, and that strip has no carved fur. Ring J1 v6 has 0.19 mm of room all round in the file. The opening for ring J2 is as it was, except 3.8 mm2 filled right at its ledge; J2 itself was not laid in the file. 302 cm3. Not sliced, not printed. Pictures `3mf/reggie_middle_oak_choices_v1.png` and `3mf/reggie_middle_most_oak_v5.png`, scripts in `scripts/reggie_middle_oak_v5`. The print file was sent in chat and is not in this public repository.
- **Metal rings over the thin walls (Dr. O, 2026-12-26):** the metal rings go over the thin walls, so those walls are covered instead of redone. Measured the same day: joining ring J2, the leg rings and the white heart sheet have no thin spots. Joining ring J1 v6 is under 1 mm in places in its top 4 mm, the lip that goes inside the middle; it is inside the body, so a metal ring outside does not reach it.
- **Front v11, looked at up close, 2026-12-26:** in the places checked, what is still thin above the joining edge is sharp corner tips, a few feathered ends of the liner inside, and thin strips along the leg openings; the wall beside them is solid. One small slit is left inside the wall near the top of the chest. J1 v6's lip is a double wall with a slot, and the outer one is broken in places. What the slot is for is not written down, so the ring has not been changed.
- **Metal rings, screwed on: the new plan for all the dogs (Dr. O, 2026-12-26).** Metal-colored rings go over the pieces where they meet and are held with screws. Each dog's rings are in its own signature metal: copper for Reggie, gunmetal for Biscuit, silver for Mochi. Where older notes on seams and joins in this book say otherwise, this plan comes first. For Reggie's body: They cover the thin, gapped edges and hold the pieces together. Not drawn yet; width, thickness and screws still to be settled. The J1 joining ring looks to be printed already and sitting in the wide end of the middle (Dr. O's photo, 2026-12-26), so its file stays as it is.
- **Reggie first (Dr. O, 2026-12-26):** get everything on Reggie printed, see what fits, then work on Biscuit and Mochi.
- **Thin edges, all of Reggie, measured 2026-12-26** (share of the edge under 0.84 mm, at its worst): rear leg tops about 80%, middle's front end about 70%, rear body where it meets the middle about 45%, printed front leg tops 30 to 40%, front v11 about 15%, middle's back end under 10%. All within 8 to 9 mm of the edge. The files were drawn with the inner half of the wall taken away there, 8 mm deep, to make room for the joining ring (session notes, 2026-12-09). New dogs: do not thin the wall for a joint, add the ring to the inside of a full wall.
- **Neck piece with the servo in it (Dr. O's idea, 2026-12-26), drawn, not printed:** the head and body snap together with the servo, so the head comes off for packing. Biscuit's concept picture shows a separate neck piece; Reggie's body does not have one yet. Dr. O's reason, and the biggest worry about selling the dogs: the servo is the part that quits working, and the screws work loose even with Loctite. Goals: the servo comes out with the piece and can be swapped without opening the dog, its weight is carried by a bearing and not by the servo shaft, and no screw has to stay tight for the head to turn. **Do not print front v11.** The neck piece and chest v12 take its place.
  - **Reggie's pieces, decided by Dr. O, 2026-12-26:** head, neck, and three torso pieces (front, middle, rear), plus legs and tail. The neck comes off the old front; the front stays one print with the heart door.
  - **Front in two prints (Dr. O, 2026-12-26: "Maybe we should break that into two prints"):** the neck piece and the chest. Trial cut only, picture `3D_printer_files/3mf/reggie_neck_piece_trial_cut_v2_picture.jpg`; there is no print file yet. The cut is flat, square to the neck, 38 mm below the collar edge: neck piece about 40 mm (1 5/8 in) tall and 163 x 161 mm across, chest 151 mm tall when printing. The wall at the cut is at least about 2.4 mm. It clears the top of the heart shield by about 6.7 mm (1/4 in), so the copper trim has to sit on the neck piece, not across the seam. A shallower cut, 34 to 36 mm down, goes through walls about 0.6 mm thin, which need filling in the new file. The old shelf for the deck is joined to the body along one side only, so it is to be redrawn.
  - **How his head turns is IMPORTANT (Dr. O, 2026-12-26):** it must turn the way a real dog's head turns, and the servo's angle must not be left to the installer. The mount is to be drawn so the servo fits only one way. Picture, 30 degrees each way: `3D_printer_files/3mf/reggie_head_turn_angles_v2_picture.jpg`. Servo leaning 33 degrees with the neck: seam stays closed, head leans over about 16 degrees. Leaning 16: head leans about 8, a step shows at the seam. Straight up: head stays level, the seam opens. **Dr. O picked 33 degrees, leaning with the neck, 2026-12-26.**
  - **His printed head (Dr. O's photos, 2026-12-26):** the bottom is open, with a stepped recess, and a fist fits inside. All three head files with an open bottom have the same recess: 101.5 mm across, 6.5 mm deep, with a 90 mm opening. **Weighed by Dr. O, 2026-12-26: 2.2 lb (1.0 kg).** The slicer's earlier 1.43 kg (3.2 lb) was too high. Its balance point is worked out as 66 mm in front of and 96 mm above the neck joint.
  - **Load on the head servo, worked out for the weighed 1.0 kg:** leaning 33 degrees, up to about 0.3 kg cm at 30 degrees; leaning 16, up to about 0.65; straight up, none from the weight. The balance point is 6, 38 and 66 mm off the turning line, so straight up has the most weight to swing. Bearing friction is not included. The weight itself has to sit on the bearing in all three.
  - **Neck piece v1, drawn 2026-12-26, not printed:** picture `3D_printer_files/3mf/reggie_neck_parts_v1_picture.png`, scripts `3D_printer_files/scripts/reggie_neck_v1`. Print files were sent to Dr. O in the chat, not put here. Servo leans with the neck, 33 degrees, on the true middle. `1_START_FIRST_Reggie_neck_test_and_servo_plates_v1` is a two-ring test of the twist lock, the bearing plate and the servo plate. `2_Reggie_neck_piece_v1` is the neck. The posts on the bearing plate are two widths, so the servo plate goes on one way only.
  - **Neck with an oak throat, v2 (2026-12-26):** `3_Reggie_neck_oak_throat_v2.3mf`, same shape as v1. The v1 file had a cream patch down the throat, about 7 percent of the surface; Reggie's face and chin are oak, so it is oak now. Three filaments: black, oak, brown. The new chest should not have cream either. Suggested 4 walls, 25 percent infill, supports on. Rough guess 12 to 16 hours, not from a slicer.
    - **Sized from notes, to check on the real parts first:** lazy Susan 71 mm square, holes 59 mm apart, 9 mm thick; servo MG996R.
    - **Screws, all with nylon lock nuts:** four #6-32 x 1/2 in (lazy Susan to bearing plate), two #6-32 x 1 3/4 in (servo plate to posts), four M4 x 16 (servo), four M3 x 16 (bearing plate to neck). Lengths worked out, not tried.
    - **Not drawn yet:** the disc and inside clamp for his head.
  - **Servo line in fronts v11 and earlier is off center, measured 2026-12-26:** 12 mm (about 1/2 in) from the middle of the neck cut, 8.2 to the side and 8.8 toward the front. The old neck was matched to the body to about 0.1 mm to measure it. That side of the rim is missing in v11. The new neck piece goes on the true middle. His head is sculpted looking about 11 degrees to one side.
  - **Chest, front v12, drawn 2026-12-26, not printed and not run through the slicer:** takes the place of front v11. Picture `3D_printer_files/3mf/reggie_chest_v12_picture.png`, scripts `chest4.py` and `rend2.py` in `scripts/reggie_neck_v1`. Print files were sent to Dr. O in the chat. The heart door and the board's room are unchanged from v11.
    - **The lock ring is its own print** (`4_Reggie_chest_lock_ring_and_switch_test_v1`), so its spring catch prints flat, and a broken catch means a new ring and not a new chest. One side is flat, so it goes in one way only. Five M3 x 10 screws with five M3 nylon lock nuts underneath. Length worked out, not tried.
  - **Chest v12 is on hold, do not print it (2026-12-26).** Dr. O is adding robot parts to this chest, since it is being redone anyway: riveted straps from the shield's top corners over the shoulders, a second strap behind the shoulder, and a round shoulder disc with an arm down to the elbow disc, as in Dr. O's concept picture. Not drawn yet. Which of them go on this Reggie is still to be confirmed. The neck, the lock ring and the lock test are not on hold.
  - **New chest with robot parts, draft 1, 2026-12-26, a picture only, not a print file:** Dr. O's three dog picture sets the look: riveted copper strap, shoulder discs with arms, and paws separate from the legs. The strap is one copper piece, 23.8 cm3, running from one shield corner round the back of the neck joint to the other. It sits in a seat in the chest and the neck piece holds it down. In the drawing it does not run into the neck, shield, lock ring or switch. Each arm is a copper piece on two M3 screws, with a 34 mm shoulder disc. Still to do: the second strap behind the shoulder, whether the strap can be put on by hand, whether the arm lines up with the disc on front legs v4, thin walls, closed pockets, colors. Picture `3D_printer_files/3mf/reggie_chest_robot_parts_look_v1.png`, scripts `chest13_*_draft.py` in `scripts/reggie_neck_v1`.
  - **Strap, draft 2, 2026-12-26, picture only:** Dr. O saw that both strap ends missed the shield. They came in about 10 mm too high and stood proud. Both now curve down and meet the shield's top corners, level with its face. The strap was also catching on the fur when lifted; its inside is eased and in the drawing it now slides on and off from the neck side. Still to check: a few narrow places along the strap's edges. Picture `3D_printer_files/3mf/reggie_chest_strap_ends_v2.png`, script `chest13_strap_draft_2.py`.
  - **Colors, decided by Dr. O, 2026-12-26:** oak is what keeps Reggie from looking like a plastic print, and it is what makes his face beautiful. Middle torso: black and cocoa brown at both edges to match pieces 1 and 3, with more oak through the middle. All four legs: black and cocoa brown at the top where they meet the body, more oak in the rest. Front legs v4 as drawn: 62% oak on the left and 67% on the right, about half black in the top fifth, nearly all oak at the bottom.
  - **How the tail goes on, checked in the printed files 2026-12-26, not tried with a servo:** a small MG90S servo (not the MG996R from the neck) drops into the slot in the shelf inside the rear body, shaft up. The slot is 23.4 x 12.6 mm, from remembered servo sizes. The servo's plastic horn sits in the pocket under the tail arm (22 x 50 x 4 mm, `6_Reggie_body_tail_arm_v2`) with a screw through the arm's hole. The other end of the arm rests on top of the bar inside the tail and was meant to be glued. The opening is wider than the tail on purpose, so the tail can swing about 25 degrees each way. **Weak points:** the notes give no screw holes for the servo, glue makes a servo swap hard, and the servo's small shaft carries the whole tail. Do not glue it. A new arm that comes off and carries the weight is the idea to draw next, if Dr. O wants it, without reprinting the tail or rear.
  - **Tail servos on hand (Dr. O, 2026-12-26):** DIANN MG90S micro servos, 12 (two 6-packs). No size sheet for that brand was found. Other sellers give 22.8 x 12.2 x 28.5 mm, and one gives 22.2 x 12.6 x 31 mm, which would be tight in the 12.6 mm wide slot. The distance between the two ear holes was not found; measure a real one before drawing the new arm and servo screws. **Size from Dr. O's listing, same day:** body 22.4 x 12.1 x 22.8 mm, 31.8 mm across the ears; a 27.7 mm mark that looks like the distance between the ear holes; straight horns 21 and 31.5 mm. It should drop into the 23.4 x 12.6 mm slot.
  - **Copper tail joint, Dr. O's idea, 2026-12-26 ("we can make a copper piece over the two, like a robot would have", "make it totally intentional"), draft 1, picture only, not a print file:** the tail (about 47 mm at its base) does not fill the opening (about 69 mm wide), so copper covers both. A riveted copper plate follows his rump and holds a round socket; a copper ball turns inside it; a ribbed two piece clamp grips the wide base of the tail, held by two screws. The printed tail and rear are kept, no holes in the tail. In the drawing it swings 15 degrees each way and touches nothing, closest gap 0.78 mm. The tail sits about 12 mm farther back and 4 mm higher than first drawn. **Still to draw:** the pivot and floor that carry the tail's weight, the slot that pushes on the servo's horn so the servo only turns, how the plate screws to the rump, thin walls. Picture `3D_printer_files/3mf/reggie_copper_tail_joint_look_v1.png`, scripts `scripts/reggie_tail_joint_v1`. Replaces the plan to use the printed tail arm.
  - **Copper tail joint v1, print file drawn 2026-12-26, not printed and not run through a slicer:** `14_Reggie_copper_tail_joint_v1.3mf`, sent to Dr. O in the chat, not kept here. Nine copper pieces, about 81 cm3: plate, ball, guide, clamp top, clamp bottom, four nut holders. Goes with the printed rear v5 and tail v2. The plate and guide carry the tail, a pin on top of the ball turns in the plate, and a slot in the ball takes the servo's straight horn, so the servo only turns it. **Hardware, all M3 with nylon lock nuts:** 4 of 16 mm (plate to rump), 3 of 12 mm (ball to clamp), 2 of 12 mm (clamp halves), 2 of 10 mm (guide). That is 11 screws and 11 nuts. Four holes to drill in the rump, 9/64 in, through the plate's own holes. The nut holders go on inside the rump, so they go in before the middle is joined to the rear; glue them to the wall so they stay when a screw comes out. **Checked in the drawing:** swings 15 degrees each way with nothing touching, slides in and out from behind, real screw and nut sizes fit. Not known until it is held against the real servo: how high the shaft and horn stand; the drawing puts the horn 12.5 to 14.5 mm above the shelf. Swing must be held to 15 degrees each way in the code. Picture `3D_printer_files/3mf/reggie_copper_tail_joint_v1_picture.png`, scripts `tfinal.py`, `tpack.py`, `thick3.py`, `tsave.py`.
  - **Back legs do not match the body, found by Dr. O on the prints, 2026-12-26:** "looks like they belong to a different dog." The body is black and brown right down to the joint and the back leg starts out light tan, and the leg's top edge stands out past the body in the photo. The cause has not been checked in the files.
  - **What the photo shows, checked 2026-12-26 against the real files (rear v5, both back legs v2):** the leg held up in Dr. O's photo is his LEFT back leg, held on his RIGHT side, so the light inside of the leg faces out. The streaks and the crease match the left leg's file. Measured: on its own side each leg's top edge follows the socket to about 0.3 mm outward and 0.7 mm inward; on the wrong side it stands out about 3 mm. On the right side the right leg starts out black and brown and carries on from the body. **Dr. O tried the legs on their own sides the same day: "The rear legs are absolutely fine. We do not need to reprint them."** The printed back legs v2 stay. The thin top edge of these legs is a separate matter and is still there. Which side is which: with the dog facing away from you, his left leg goes on your left.
  - **Paws, decided by Dr. O, 2026-12-26: separate paws on the front two legs only.** The back legs stay one piece with their paws.
  - **All four legs are to be reprinted with the robot look and the fade (Dr. O, 2026-12-26):** *"we wanted new legs for the robot look, we may as well reprint with the robot look and do the fade."* Front legs v4 and their two plain feet already have both. Checked at every printed layer height sampled (0.8 mm apart), 2026-12-26: no thin walls in the way of printing, only small slivers. The back legs are to be drawn to match: strong closed top band, copper joint, black and brown at the top fading to tan. They need Dr. O's back leg v2 files and rear v5.
  - **Numbered files in Dr. O's `Reggie_body_pieces_v2` folder, 2026-12-26:** 1 lock test and servo plates, 2 lock ring and switch test, 3 neck, 4 saved for the new chest, 5 heart shield, 6 heart and screw rings, 7 ring J1, 8 ring J2, 9 leg rings. Older files are named OLD_do_not_print or PRINTED.
  - **One switch, and only one (Dr. O, 2026-12-26):** the small round 2 pin rocker (KCD11 type, 15 mm body, 16 mm face), arriving 2026-12-27. It is his main switch. It sits on his left shoulder blade, just behind the neck seam. There is no separate nap button and no switch under his belly. The 6 pin toggle used on the twins is not for him: it sticks out, and little hands would love to flip it. Hole 15.2 mm in a 2 mm panel. A test tile with the same hole is in the lock ring file: try the switch in it before the chest is printed.
    - **Open:** with two pins it can shut off the servo battery or the board battery, not both the way the twins' switch does. How the other one turns off is not settled.
  - **Lock, drawn and tried on the computer only:** a 32 degree twist with three lugs and a spring catch, let go with a 3 mm hex key through a small hole in back. The first drawing used the old off-center line and is to be redone.
- **RULE for every dog (Dr. O, 2026-12-26): no thin walls and no gaps in any new file.** The metal rings cover what is already printed; they are not a reason to let it happen again. Dr. O: *"but it does NOT mean we want it to happen in future iterations."* The fault was in the files, not the printer. Before any body, leg or head file goes to Dr. O to print, it is measured layer by layer for thin walls, empty pockets and breaks, joining edges first, and fixed. If something thin has to stay, Dr. O is told where before printing.
- **Left to print (Dr. O's folder screenshot, 2026-12-24), in the order of the file numbers:** `1_Reggie_body_ring_J1_front_middle_v6`, `2_Reggie_body_ring_J2_middle_rear_v6`, `3_Reggie_body_ring_legs_all_four_v6`, `4_Reggie_body_torso_3_rear_black_inside_v5`, `7_Reggie_body_torso_1_front_heart_door_black_inside_v11` (all .3mf; since 2026-12-26 do not print the v11 front, the neck piece and chest v12 take its place). There is no 5 or 6 in the main folder. Old and finished files are in its `archive` and `printed` folders, whose contents were not seen.
- **Bench log sections:** The dogs: touch and tail (2026-10-24).

- **Talking with the dogs in the 3D store (Dr. O's idea, 2026-12-25: "in the way we can talk to Ted, we can do the same for the dogs"):** walk up to Biscuit, Reggie or Mochi in the K9 Command Center and type to them, the way Ted works. Each answers in character and the words show on the screen. Who they are is in `netlify/functions/store-chat.js` (`DOG_SELF`), taken from Dr. O's notes of 2026-12-24 and their words on the robots page. The Good Company versions list other breeds (Biscuit a golden retriever, Mochi an English bulldog), so those were not used. The play area with the hurdles is out of the store, also Dr. O, 2026-12-25.


### Metal parts: paint and mixed metals (Dr. O, 2026-12-27)

- **Dr. O's concern:** metal filament looks like plastic and may cheapen the dog. Two fixes from Dr. O: paint it like ALICE's face plate, or mix two metals on a dog, such as gunmetal and copper or gunmetal and silver.
- **Suggested, not decided:** both. Reggie aged copper with gunmetal, Biscuit gunmetal with copper, Mochi silver with gunmetal, the second metal on the shoulder discs and rivets.
- **To try first:** paint one arm from file 10 and hold it beside the unpainted one.
- **When painting:** none on the tail joint's ball and socket or in screw holes, a clear matte coat over it, fully dry before anyone touches it, and before the dog is assembled.
- **Paints used on ALICE's plate:** Dr. O will look and say which.

### Reggie's full screw list, all pieces drawn so far (2026-12-28) (older, replaced by the current guide at the top of Chapter 11)

| Size | Total | Where |
|---|---|---|
| M3 x 10 mm, low round head | 25 | lock ring 5, servo link 4, front paws 4, tail joint 2, battery cover and tray 10 |
| M3 x 12 mm | 11 | heart shield 4 (copper or bronze color), shoulder arms 2, tail joint 5 |
| M3 x 16 mm | 10 | mounting plate to neck 4, shoulder arms 2, tail joint 4 |
| M3 x 30 mm | 4 | head clamps |
| M3 nylon lock nuts | 36 | all of the above except the battery cover (no nuts) and the heart shield |
| M3 plain hex nuts | 4 | heart shield |
| M4 x 16 mm, and M4 nylon lock nuts | 4 and 4 | neck servo |
| #6-32 x 1/2 in, round or pan head | 8 | lazy Susan, 4 below and 4 above |
| #6-32 x 1 3/4 in | 2 | servo plate |
| #6-32 nylon lock nuts | 10 | the ten above |

Lengths worked out, not tried. Not on the list: the copper seam bands (not drawn yet) and the small screws that come with the servos.

### Neck and head parts, file 04 version 2 (2026-12-28), drawn, not printed (older, replaced by the current guide at the top of Chapter 11)

- **Print `04_Reggie_neck_and_head_parts_ANY_v2`, not v1.** Sent to Dr. O in the chat, not kept here. Eight pieces, any one color, flat on the bed, supports off, about 145 cm3: mounting plate (called bearing plate before), servo plate, head disc, servo link and four clamps. The two lock test rings from v1 are left out, because the real neck and chest now exist to test. Scripts: `3D_printer_files/scripts/reggie_head_disc_v1`. Picture: `3D_printer_files/3mf/reggie_head_disc_and_clamp_v1_picture.png`.
- **Why v2:** the lazy Susan's holes, worked out from Dr. O's photo of it in the neck, are 57.5 to 59 mm apart. The v1 holes only suited about 59. Now they are slots that take about 57.5 to 60.
- **How the head holds on:** four clamps park inside the 90 mm opening, swing out over the step inside the head and pull down. The servo's square post slides in the disc, so the servo only turns the head and the lazy Susan carries the weight. For travel the head stays on the neck, and the neck twists off the chest.
- **Screws, nylon lock nuts on all but the horn:** 8 of #6-32 x 1/2 (lazy Susan, 4 below and 4 above), 2 of #6-32 x 1 3/4, 4 of M4 x 16, 4 of M3 x 16, 4 of M3 x 30 (clamps), 2 to 4 of M3 x 10 (link to horn). Head width of the #6 screws 7 mm or less.
- **Order:** the 1 3/4 screws go down through the mounting plate first, then lazy Susan bottom, then plate to neck, then disc, all before the head. The servo unit slides up last.
- **Thin spots that stay:** about 1.2 mm beside the link's center hole, about 1.5 mm outside the four neck screw holes of the mounting plate, about 2.1 mm at the clamp nuts.
- **Checked in the computer:** no overlaps from 25 degrees one way to 25 the other. **Not known:** the horn that comes with the servo, and how thick the step in the printed head is (clamps take 7.5 to 13.5 mm).
- **Servo screws on the older robots come loose even with Loctite (Dr. O).** Which screws, and why, is not known yet. From here on Dr. O installs the servos.

### Torso prints: the supports need their own brim (Dr. O, 2026-12-28)

- The first front torso print (file 02) was stopped after a night because the supports did not hold. Dr. O gave the supports a brim, made them stronger, and restarted it on the morning of 2026-12-27. The other torsos had the same trouble.
- The changes are saved as global settings, so they apply to later prints. Exact settings not written down yet. Whether they hold for the whole print is not known until it finishes.
- When checking a sliced torso, look at the supports' first layer as well as the brim round the part.

### Battery cover, file 17, version 1, drawn 2026-12-27, not sliced and not printed (older, replaced by the current guide at the top of Chapter 11)

- **`17_Reggie_battery_cover_and_tray_Co_v1`:** a riveted copper plate over the belly opening of the printed middle v4, and a flat battery tray behind it. Cover 59 cm3, tray 23 cm3, one filament. Sent to Dr. O in the chat, not kept here. Picture `3D_printer_files/3mf/reggie_battery_cover_v1.png`, scripts `scripts/reggie_belly_cover_v1`.
- **Fit in the drawing:** the plate laps 4.5 mm over the fur all round and touches nothing. The tray (76 x 92 mm) passes through the opening (80 x 98 mm). Room for a battery pack inside the tray's edge: about 70 x 86 mm.
- **Screws, no glue, no nuts:** 6 of M3 x 10 through the cover into the holes already in the middle, 4 of M3 x 10 through the tray into the cover. Two hook and loop straps, 20 mm wide or less, hold the battery.
- **Printing:** the cover stands on its low edge with an 8 mm brim, the tray lies flat. Thinnest places are around the side screw heads, a little under 1.5 mm.
- **Not known:** the size of the real battery pack, and how the second battery turns off.
- **Rings 14, 15, 16:** one color copies (`ONE_COLOR_v6`) are in Dr. O's folder beside the originals, 2026-12-27.

### New chest, files 4 and 16, and what prints next (2026-12-26) (older, replaced by the current guide at the top of Chapter 11)

- **File 4, `4_Reggie_chest_strap_and_arms_v13`:** the chest with a seat for the copper strap and four screw holes for the shoulder arms. One solid piece, 399.7 cm3, 223 x 220 x 152 mm. Black, oak and brown only: the chest cream is oak now.
- **File 16, `16_Reggie_copper_strap_and_arms_v1`:** the strap with rivets and two shoulder arms, one filament, 35.8 cm3. The arms start level with the copper on the front legs and end in a ringed disc.
- **Screws for the arms, metal, no soldering:** 2 of M3 x 12 (discs) and 2 of M3 x 16 (lower holes), with 4 nylon lock nuts from the inside. Put them in before the chest joins the middle. The strap has no screws; it rests in its seat.
- **Checked in the drawing:** nothing overlaps, the opening at the joint with the middle is unchanged, the neck and lock ring still clear. A few fur tips stay under 1 mm; the largest patch is about 10 mm3 near the neck opening. **Not sliced and not printed.**
- **Neck:** the oak throat version (`3_Reggie_neck_oak_throat_v2`) is printing. Slicer: 10h30m, 263 g. The old white throat neck is in `archive`.
- **Order:** Dr. O chose a torso piece for the long print starting that night. The middle (file 15) is ready for that. File 1 (neck lock test) comes before the chest, because the chest holds the other half of that lock.


### Reggie's files renumbered in print order (Dr. O, 2026-12-26) (older, replaced by the current guide at the top of Chapter 11)

The letters are the spools: **Bl** black, **Oa** oak, **Br** brown, **Co** copper. Spots 1, 2, 3, 4 in that order. ANY means one color of any kind. These numbers were replaced on 2027-01-01 by the print list at the top of Chapter 11.

01 neck (Bl-Oa-Br, printing) · 02 front torso (Bl-Oa-Br) · 03 middle torso (Bl-Oa-Br) · 04 neck lock test and servo plates (ANY) · 05 neck lock ring and switch test (ANY) · 06, 07 front legs left, right (Bl-Oa-Br-Co) · 08, 09 front paws left, right (Bl-Oa-Br) · 10 bands: strap and arms (Co) · 11 heart shield (Co) · 12 heart and screw rings (white PETG) · 13 tail joint (Co) · 14 ring front to middle · 15 ring middle to rear · 16 leg rings · 17 battery cover and tray (Co).

- **03 is on hold (Dr. O, 2026-12-26):** more oak alone is not worth a reprint, so the printed middle torso (v4) stays for now. Hold the new front torso against it first, and print 03 only if the seam looks bad.
- Files 14 to 16 (v6 rings) still carry cream in their coloring; the printed set is v4.

### Dr. O's own Reggie: cut plan, version 1 (2026-12-25)

A fresh build from `Reggie_robot_v1.glb`, 640 mm tall, straightened, screwdriver left out. It does not have to match anything already printed. **This is a plan with numbers and pictures. There are no print files yet.** Pictures: `3D_printer_files/plans/reggie_new_cut_plan_v1/`, assembled and pulled apart. Front v10 and front legs v2 belong to the first Reggie and are not on hold.

| # | Piece | How it sits on the printer | Room it takes, mm | Grams | Hours | Colors |
|---|---|---|---|---|---|---|
| 1 | Head | on the neck cut | 231 x 231 x 187 | 697 | 57 | black, tan, brown |
| 2 | Collar ring | flat | 168 x 168 x 24 | 80 | 7 | copper, black |
| 3 | Front body | on the front strap cut, neck up | 247 x 247 x 182 | 767 | 62 | black, tan, brown, copper |
| 4 | Shield hatch, heart | flat, not sliced yet | about 98 x 70 | not sliced | not sliced | copper; heart white, its own piece |
| 5 | Name tag | flat, not sliced yet | about 24 x 40 x 3 | not sliced | not sliced | copper |
| 6 | Middle body | on the back strap cut | 224 x 224 x 128 | 453 | 32 | black, tan, copper |
| 7 | Rear body | on the back strap cut, tail end up | 200 x 200 x 169 | 585 | 46 | black, tan, brown, copper |
| 8 | Tail | on its cut end | 109 x 110 x 179 | 184 | 14 | black, tan, brown |
| 9, 11 | Front legs | lying on the flat inner side | 204 x 203 x 64 | 294 each | 19 each | black, tan, brown, copper |
| 10, 12 | Front feet | sole down | 84 x 84 x 76 | 83 and 81 | 6.5 each | black, tan, brown; copper ring on the left |
| 13, 15 | Back legs | lying on the flat inner side | 225 x 225 x 73 | 414 and 422 | 27.5 each | black, tan, brown, copper |
| 14, 16 | Back feet | sole down | 77 x 77 x 54 | 66 and 67 | 5 each | black, tan, brown |

The 14 body pieces come to about 4.5 kg and 333 hours (14 days) of printing, supports included. That is from PrusaSlicer, one color at a time. Color changes add time and wasted filament and are not counted. Every piece fits the 270 mm bed; the front body is the tightest, 11 mm to spare on each side.

- **Seams:** head on the upper edge of the collar, body cuts along the front and back straps, legs along the model's own shoulder and hip grooves, feet at the ankle. In the pictures the body cuts run down the strap. In the print files each strap is to stay whole on one piece and lap over the joint, so the seam sits in the strap's dark edge.
- **Joins, no soldering and no glue:** body pieces have an 11 mm flange inside, joined with about eight M3 x 16 screws and nylon lock nuts per seam. Each leg sits in its own pocket in the body and is held by four M4 screws from inside, through a pad thickened to about 8 mm, into nuts trapped in the leg. Feet use the version 2 joint: tongue, two M3 x 10 screws, two nylon lock nuts. The shield hatch uses four M3 x 12 screws and four nuts. The last body seam has to be reached through a hatch in the belly of the middle body. Screw and nut places are not drawn yet.
- **Leg tops:** the whole round shoulder or hip is one piece with the leg, 64 to 73 mm thick, with the metal joint at full width on top of solid walls. Legs get 8 walls (3.4 mm) and 15 percent fill, 4 mm or more under the metal. Lying down, the print layers run along the leg, which is the strong way. By hand calculation, counting only a 3 mm shell and none of the fill, a 30 N (3 kg) sideways push at the sole gives at most about 0.7 MPa. The screw joints and the feet are not worked out, and nothing has been printed or tested.
- **Body walls:** 4 mm.
- **Room inside (tried in the hollow; space left on the tightest side):** round board behind the heart, 62 x 60 x 50 allowed, 9 mm. Neck ring 76 x 13, 13 mm. Head servo MG996R, 38 mm. 4 AA holder low in the middle body, 75 x 70 x 25 allowed, 9 mm. Second battery or servo board, 34 mm. Tail servo, 27 mm. Two sided toggle, 31 mm. Each was tried alone, without wires, screws or holders.
- **Shield hatch:** the shield as drawn in the model is too small for the board to pass. Made 5 mm bigger all round (about 98 x 70 mm), it passes, with a 2 mm edge for the hatch to rest on.
- **Neck:** the collar is an oval, 136 x 163 mm, tilted 42 degrees. When the head turns, its edge steps past the collar, up to about 7 mm at 30 degrees. The servo has only a small load: about 1 kg cm for a 0.95 kg head.
- **Paw reader:** the left front paw has the ring, about 32 mm across in the model. The reader's own bezel is 36 mm, so the ring grows a little. The ring ends 3 mm below the ankle cut, so the front ankle cut may have to move up to about 90 mm. The reader's nut still has to be measured.
- **Tipping:** about 5.0 kg with parts (estimated). It should tip past about 22 degrees to the side and 34 degrees to the front. A sideways push of about 10 N (1 kg) at the top of the head is enough to tip it. Someone qualified should look at that before a child is around it.
- **Colors:** taken from the model's own picture at 2 mm for the plan. The print files are to use the full picture, so the fur edges come out clean. The tongue is pink in the model and shows tan here: pink would be a fifth color.
- **For Dr. O to decide:** where the on/off switch goes, a pink tongue or not, and what goes in the head (this model has solid eyes and no place for a screen).
- **Needed for the print files:** the full model, which is only on Dr. O's computer (99 MB). The plan was made from a 2 mm copy that is too soft to print from.

### Chapter 12. Mochi

- **Who:** a French bulldog, male, the small one. A dog of few words: "hi."
- **Host body:** Sunraymascota fiberglass dog mannequin.
- **What makes him different:** tail wag and touch. Idea Dr. O liked, not built: a heartbeat or purr felt through the body when he is held.
- **His move, Dr. O, 2026-12-24:** his second servo drops both back legs, so he sits. To plan for: the servo has to lift his back end when he stands again, and the hip gaps can pinch fingers.
- **Signature metal: silver (Dr. O, 2026-12-25).** One metal for the whole dog: shield, straps, leg joints and reader ring. Silver filament is still to buy; gunmetal, bronze, gold and copper are on hand.
- **Voice, Dr. O, 2026-12-24:** a British accent. A grunt, or a word or two if you are lucky. He loves old pizza, trash cans and balls.
- **Status:** planned, full size, one of the next two after Reggie. Nothing drawn yet.
- **Bench log sections:** The dogs: touch and tail (2026-10-24).

### Chapter 13. Lumvivo (the Holopod)

- **Who:** the hologram box. In the fireside chat, it speaks as whichever character it is showing.
- **Host body:** _Dr. O to fill in._
- **Bench log sections:** Fireside chat: one speaker at a time (2026-10-29).

---

## Part 4. Sold on their own

### Word bowls and pretend dinners (Dr. O, 2026-12-24)

- **What it is:** a display dog bowl with a word round the front in raised white letters that look like LEDs, and a pretend dinner molded to sit in it. Dr. O's idea and design decisions.
- **Decoration only. Not for real food or water. Not a pet toy.** The warning is in white on the floor of the well, where it shows when the dinner is lifted out. It is also cut under every bowl and under every dinner.
- **Sold separately from the robots.** Dr. O's decision. A bowl needs no robot and no part of one.
- **The word is a setting.** Any name, day, meal or short phrase of up to 12 letters, numbers and spaces. The bowl, rim and letter colors and the size are settings too. The names (REGGIE, BISCUIT, MOCHI) and the seven days are the first ones, not the whole list.
- **Size is 1 to 1.25, never smaller.** One number scales the bowl and its food together, and the pretend ball has to stay at least 50 mm across to keep it well clear of choking size.
- **Any dinner goes in any bowl.** All bowls are one size, so a customer can mix them.
- **The first dinners:** pizza and ball; trash can treat (an empty can marked MYSTERY MEAT and a crumpled wrapper); biscuit and leaf. Each has a bed of kibble molded to the bowl.
- **Status: v2 is drawn, not printed, not test fitted.** Print one bowl and one dinner before making more.

**DO NOT PRINT v1.** `word_bowls_v1` and `pretend_food_v1` are kept only as a record. In v1 the middles of letters like O, D and A sat on thin necks and could snap off in choking size pieces, the piece that held the letters in had too small a catch, and the treats were only glued.

**What v2 changed**

- The letters are part of the bowl. The wall behind them is solid, 3 mm thick, and each letter is wider inside the wall than at the front, so it is locked in as well as fused. There is no separate letter strip, no keeper, no pins to snip and nothing to put together.
- Each treat sits on pegs as well as glue.
- The food has 4 walls and 20% infill, in place of 2 walls and 8%.

**Size:** 190 mm across the bottom, 56 mm tall. The bowls do not nest.

**Print files** (Snapmaker U1): `3D_printer_files/3mf/word_bowls_v2`, one plate for each bowl, and `3D_printer_files/3mf/pretend_food_v2`, three plates for each dinner. The files carry 4 walls and 20% infill; do not go lower. Keep supports off in Orca. The files do not carry the filament choice, so set the filaments in this order. All of it is PLA.

| File | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Every bowl | bowl | rim | white (letters and warning) | |
| Food, plate 1, kibble bed | mocha brown | caramel | burgundy | |
| Pizza, plate 2 | green | orange-gold | caramel | burgundy |
| Ball, plate 3 | green | ivory | | |
| Can, plate 2 | copper | blue | ivory | black |
| Wrapper, plate 3 | orange-gold | burgundy | ivory | |
| Biscuit, plate 2 | ivory | caramel | orange-gold | |
| Leaf, plate 3 | burgundy | orange-gold | | |

**Filament, estimated from the drawing, before purge waste:** each bowl 219 to 223 g. Pizza and ball 250 g, trash can treat 309 g, biscuit and leaf 288 g.

**Putting a dinner together (no soldering):**

1. Dry fit each treat on its pegs. It should sit all the way down.
2. Mix a two part clear epoxy for plastic, such as J-B Weld ClearWeld.
3. Put epoxy on the pegs, in the holes and over the pocket, and press the treat down.
4. Glue the leaf onto the biscuit the same way.
5. Let it cure for as long as the package says before anybody handles it.
6. Pull on each treat by hand. If one moves, the dinner is not finished.

**Lights:** the bowl is shown and sold unlit. Any light added later needs its own safety check, and would be one strip of 1 W or less, cut to the word, never coiled up, and kept away from pets and small children.

**To look at on the first print:** the undersides of the letters, the wrapper and the kibble, which print with no supports; whether the letters are well fused to the wall; and how the treats fit on their pegs.

**To make another word:** `3D_printer_files/scripts/word_bowls_v2/make_word_bowl.py` shapes the bowl and writes its design files, and `make_food.py` shapes the food.

### Dog food from Dr. O's Meshy models (`dog_food_v1`)

Dr. O's nine foods, one solid piece each, flat on the bottom, four colors at most. Print files: `3D_printer_files/3mf/dog_food_v1/big` for the full size dogs and `.../mini` for the minis. Picture of all nine: `Food_ready_to_print.png` in the same folder. **Status: drawn and test sliced, not printed yet.**

PLA, 0.4 nozzle, 0.2 mm layers, **4 walls, 20% infill** (set these in Orca; the files do not carry them). Times and weights are from a test slice in a different slicing program, with one color and no purge waste, so expect Orca to say more.

| Food | Big | Mini | Supports | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|---|---|
| Pizza | 100 mm, 39 g, 3 h 28 min | 39 mm, 4 g, 23 min | off | tan | yellow | red | green |
| Burger | 75 mm, 70 g, 5 h 55 min | 30 mm, 7 g, 41 min | **on** | gold | brown | red | green |
| Biscuit | 70 mm, 51 g, 4 h 14 min | 27 mm, 5 g, 26 min | **on** | gold | cream | | |
| Waffle | 90 mm, 46 g, 4 h 13 min | 35 mm, 5 g, 34 min | off | gold | | | |
| Chicken | 110 mm, 47 g, 3 h 55 min | 43 mm, 4 g, 25 min | **on** | orange brown | cream | | |
| Cake | 85 mm, 82 g, 6 h 21 min | 33 mm, 8 g, 39 min | off | cream | tan | brown | |
| Dog biscuit | 90 mm, 21 g, 1 h 58 min | 35 mm, 2 g, 12 min | off | tan | | | |
| Hot dog | 110 mm, 56 g, 4 h 37 min | 43 mm, 5 g, 29 min | off | tan | red | yellow | |
| Steak | 100 mm, 41 g, 3 h 40 min | 39 mm, 4 g, 24 min | off | brown red | cream | | |

The burger's cheese is the same gold as its bun, to stay at four colors. Decoration. Not food. Not a pet toy. The minis are small pieces, not for children under 3.

To change a size: `3D_printer_files/scripts/dog_food_v1/unpack_model.mjs` opens the Meshy copy from `store-3d/models`, then `make_food.py` makes the print file.

### Food boxes with opening lids (Dr. O, 2026-12-25, `dog_food_boxes_v1`)

Printed boxes that open like a pizza box, one for each food, sized around it. Chicken and waffles holds two waffles and one chicken. Dr. O's art goes on the lid as a sticker: every lid is the same shape as the art (720 x 766). This replaces the bought plastic boxes. **Status: drawn and test sliced, not printed yet.** Checked on the computer: the food fits, and the lid swings open 180 degrees without hitting the box.

Print files: `3D_printer_files/3mf/dog_food_boxes_v1/big` and `.../mini`, tray and lid on one plate, one color. PLA, **0.28 mm layers, 2 walls, 10% infill, supports off**. Stickers at the right size: `Food_box_labels_v1.docx` in the same folder; print at 100%.

| Box | Big | Mini |
|---|---|---|
| Pizza | 103 x 110 x 28 mm, 83 g, 7 h 39 min | 43 x 46 x 12 mm, 11 g, 1 h 4 min |
| Burger | 85 x 90 x 56 mm, 84 g, 6 h 40 min | 37 x 39 x 24 mm, 13 g, 1 h 4 min |
| Chicken and waffles | 113 x 120 x 77 mm, 152 g, 11 h 47 min | 46 x 50 x 32 mm, 21 g, 1 h 39 min |
| Biscuit | 80 x 85 x 47 mm, 69 g, 5 h 40 min | 34 x 36 x 20 mm, 10 g, 53 min |
| Cake | 89 x 95 x 78 mm, 108 g, 8 h 14 min | 37 x 40 x 32 mm, 16 g, 1 h 13 min |
| Hot dog | 113 x 120 x 39 mm, 109 g, 9 h 32 min | 46 x 50 x 17 mm, 15 g, 1 h 20 min |
| Steak | 104 x 110 x 23 mm, 78 g, 7 h 23 min | 43 x 46 x 11 mm, 10 g, 1 h 2 min |
| Dog biscuit | 94 x 100 x 19 mm, 63 g, 6 h 4 min | 39 x 42 x 9 mm, 9 g, 52 min |

**Hinge pins:** two for each box, cut from leftover 1.75 mm filament. Big 22 mm, mini 11 mm. No screws, no soldering. Line up the lid, push each pin in from the outside until it stops, and put a drop of glue on the outside end.

**Look at on the first one:** whether the pins slide in, and whether the lid snaps shut without being too tight.

### Mini robot dogs on a talking base (Dr. O's idea, 2026-12-25; mini Reggie version 1 drawn, only files 7, 13 and 14 may be printed)

Small Reggie, Biscuit and Mochi as examples of the full size dogs. All of this is Dr. O's design:

**MINI REGGIE, VERSION 1: PRINT ONLY FILES 7 (shelf), 13 (mini pizza dinner) AND 14 (mini food box).** The safety check of the design (2026-12-25) found nothing wrong with those three. The shelf may change if the box size changes. File 8 is good as a fit test only. Everything else waits for version 2. The turf lid, the bowl and the reader holder also wait until the real QR reader (due January 14) is measured. The check was done from the drawing and by arithmetic, not on a real part.

**What version 2 has to fix (from that check):**

- **Door hinge:** the 4 mm printed pins can snap. Steel pins, and a door stop far from the hinge.
- **Tipping:** about 9 to 12 oz at the head starts a sideways tip. A wider foot on both long sides, and steel low down in place of concrete.
- **Ear and tail tips:** too pointed. Round them to at least 4 mm across and thicken the upper ear.
- **Battery:** no place is drawn for it and the steps leave it out. A hard-walled place with room to swell, a cell with its own protection circuit, a clip to hold the board in place of foam, and mesh behind the speaker holes. Or no battery, if the board can run without one.
- **End panel screws:** M3 x 10, not M3 x 12. The longer ones come out near the wires.
- **Head servo:** it can overheat if the head is held still. Turn limit of about 25 degrees each way, signal off after each move, a plug-in resettable fuse, and the body in PETG. The reader's lead stays on 3.3 V and is labeled.
- **Smaller things:** screw-on feet, a lock nut and a click on the coin lock, a sealed bowl window with a "no water, no real food" label, M3 x 8 bowl screws, no grass blades thinner than 1.2 mm, captured steel nuts for the lid, a thicker front paw beside its screw, rounded box corners.
- **To try on real parts:** the servo plug may not fit down the leg, the USB-C socket must match its hole, then heat, head pull, drop and tipping.

- **Files:** `3D_printer_files/3mf/mini_reggie_v1` (14 files, colors painted on), scripts in `3D_printer_files/scripts/mini_reggie_v1`. Pictures: `images/mini_reggie_assembled_v1.png`, `images/mini_reggie_door_open_v1.png`, and `images/mini_reggie_all_turf_v1.png` (color comparison only, no print files). 3D page: https://claude.ai/artifact/586Dcg1vLPW7GLhXFimTJk
- **The dog:** made from Dr. O's model `Reggie_robot_v1.glb`, straightened, 203 mm (8 in) tall, real surface and real copper parts. Raised copper stands 0.3 mm higher so it prints. Body and head are two pieces, cut just above the collar.
- **Size:** box 253.5 x 127 x 76 mm (10 x 5 x 3 in), turf lid 256.9 x 130.5 mm. The nose is over the bowl; the tail hangs about 12 mm past the box.
- **Servo:** MG90S in the body, as in Bedtime Buddy, with the clip-on hub; at least 4.0 mm of plastic round it. Its size is from sellers' pages, not the maker's. The wire goes down a back leg in an 8.2 mm way, as in Ms. Paige. The head turns 30 degrees each way.
- **Reader:** under the bowl looking up through a fixed clear window, about 55 mm from the code (the manual says 5 to 30 cm). Not tested: glare from the window, and the manual's clear cone of 81 degrees is partly cut off by the window.
- **Cabinet:** 5 1/4 x 4 1/4 x 2 5/8 in inside, one shelf, 15 little food boxes (3 across, 5 deep). The REGGIE door has a coin lock.
- **Weight:** about 900 g of filament before supports. Two pockets beside the reader take about 285 g of concrete. Worked out, not tested: with the concrete it takes about 3.1 N (11 oz) sideways at the head to start it tipping. That is a light push for a child.
- **Not confirmed:** which pins on the round board are free for the reader and the servo, and whether the board can power the servo.

The notes it was drawn from:

- **Base:** a rectangle box, not a round one, so the dog's body can be longer than the orb's round base. Bigger than the orb's base.
- **Inside the base:** the same round board the Wizarding Orb uses (58 mm across, about 49 mm tall with its feet).
- **Moving part:** one mini servo for the head, nothing else.
- **On the base:** the dog's name on the front, and a dog bowl beside the dog.
- **Cabinet in the base:** holds each dog's mini foods and dog toys (Dr. O). Room by arithmetic, not drawn: in a box 9 1/2 x 4 x 2 1/2 in, the round board takes about 3 in at one end and leaves a cabinet about 5 1/2 in wide, 3 1/2 in deep and 2 in tall. The name can go on its door. At Reggie's mini size the dinners would be about 1 1/2 in across. The mini foods and toys are a choking hazard for small children, so these are display pieces and the door has to stay shut. A wall keeps the board and wires apart from the cabinet.
- **Turf (Dr. O, 2026-12-25):** the box could look like turf. Being drawn as a green grass top with the black and copper sides kept, plus a picture with the whole box green to compare. First box estimate for the 8 in Reggie: about 10 1/2 x 5 x 3 in.
- **Bow magnets:** the 10 x 3 mm round ones, the same as the magnet tabs. Dr. O has them already, nothing to buy (2026-12-25). To draw: two in her head and two in each bow, so a bow cannot spin, each in a pocket with a printed cover glued over it. Check that each pair attracts before gluing.
- **Selling point (Dr. O):** the built in cabinet with the food and toys.
- **Biscuit's bows (Dr. O, 2026-12-25):** her cabinet holds accessories like bows, held on her head by built in magnets. Magnets go fully sealed inside the printed head and inside each bow, since loose magnets are very dangerous if swallowed. Not drawn. Minis, foods, toys and bows get an age and small parts label, like other toys (Dr. O: small parts do not stop the build).
- **Layout schematic, layout approved by Dr. O 2026-12-25:** `al-panel/images/mini_reggie_schematic_v3.png`. The mini foods stand in little boxes in the cabinet (Dr. O); the food names on the drawing are placeholders. Sizes are estimates, not a print file.
- **QR reader in the base (Dr. O, 2026-12-25):** the minis scan their mini foods too, with the reader in the base instead of in the dog. In version 1 it is under the bowl, looking up. One reader per mini. Its plug into the round board is not confirmed.
- **Pattern to follow:** Dr. O's own minis, Bedtime Buddy and Ms. Paige (`Desktop\MINI_ROBOTS`): MG90S servo, clip-on head, wire down a leg.
- **Finish:** copper vein for Reggie, gunmetal for Biscuit, silver for Mochi. The orb's own box is shiny black with copper silk waves running through it, printed in one go.

**Sizes, measured from Dr. O's model files, 2026-12-25 (height x length x width):** Reggie 640 x 893 x 272 mm (25.2 x 35.2 x 10.7 in), to the tip of the ear and with the tail. Mochi's file `MOCHI.stl` is set at 400 x 423 x 271 mm (15.7 x 16.6 x 10.7 in). Biscuit's files are only 50 mm tall previews. Dr. O, 2026-12-25: Biscuit is taller than Reggie. About 27 in (686 mm) tall is the working size, not drawn. The mannequin listings, no longer the plan for Reggie, were 51.3, 48.9 and 70 cm tall.

**Each mini gets a little scene on the base (Dr. O, 2026-12-26):** so nobody thinks the dog lifts off. Picture: `images/mini_dogs_scenery_bases_v3.png`, a picture only, nothing drawn for printing.

- **Reggie:** a worn rug with fringe, and a mail package. He does not chew it. He is suspicious of the man who drops things off without talking.
- **Biscuit:** her fallen leaf. She is a storyteller and makes a falling leaf a drama; a visitor who sees the leaf will know (Dr. O).
  - Built in: she looks down toward the leaf's side, waits, and tells it, a longer version each time she is asked. Big Biscuit lifts her paw while she tells it.
  - **Bows (Dr. O, 2026-12-26):** she has bows, so she needs the magnets in her head. As already noted: two in the head and two in each bow, fully sealed inside. In the store she wears a pink one; the color is a placeholder.
  - Draft words, for Dr. O to change: "You see that leaf? Don't look straight at it, sugar. It's been through enough." / "It was a Tuesday. There was no wind. I want you to remember I said that. There was no wind." / "It let go, sweet pea. Nobody pushed it. And I was the only one who saw."
- **Mochi:** a ball, not food, because he has his bowl. The tipped trash can is a suggestion.
- **Built into the robot (Dr. O):** Reggie looks over at the package and talks about it.
  - To work out: he turns his head to it, waits, looks away, looks back. His head only turns, and version 2 limits it to about 25 degrees each way, so the package has to sit forward and to one side, where that turn points at it. The servo rests after each move. Not confirmed: whether the round board can run the servo.
  - Draft words, for Dr. O to change: "He came to the door. He put it down. He LEFT. He never said one word. Who DOES that?!"
- **For version 2:** the dog, rug, leaf and trash can are one piece with the top or fixed to it. The ball, package and bow are toys and lift off. Fringe as raised strands, not loose threads. If the bowl moves, the food reader under it moves too. Biscuit comes out about 12 in long at her height, so a 10 in base is short for her.
- **Not decided:** turf or a floor of their own for Biscuit and Mochi (Reggie's has a wood floor).
- **In the store, on Dr. O's yes, 2026-12-26:** all three scenes, with Reggie's package small and beside the bowl, and his head turning to look at it. Selling points: the food reader under the bowl, "All your robot dog needs: toys, food, dish, digital pantry" (Dr. O's words; the digital pantry is the cabinet), and the dog and base are one piece. **The toys (Dr. O, 2026-12-26): a ball for Mochi, a package for Reggie, a bow for Biscuit.** **They lift off and go in the pantry when not in use (Dr. O).** To draw: a shallow dip in the base for the ball, and one for the package, so they stay put. At the store's scale the ball is about 1.1 in and a shelf is only about 1 in high inside, so the ball does not fit under a full width shelf: make the shelf part width, with a full height space for toys. The ball is a choking hazard for small children, so it needs the age and small parts label. So a mini has to ship with its toy, and version 2 needs the reader working under the bowl. Still to test: the reader's plug into the round board. The pantry is a cabinet with **two doors that open** (Dr. O, 2026-12-26). Biscuit's base is longer than the other two so her back paws stay on it: about 11 1/4 in at the store's scale.

**Mini heights, decided by Dr. O, 2026-12-25:** Biscuit about 8 1/2 in, Reggie 8 in, Mochi about 5 3/4 in. By proportion Reggie is then about 11 in long with his tail, longer than the printer's 270 mm bed, so he prints in pieces. This replaces the first 6 in suggestion, and the box, cabinet and food sizes worked out for it above need redoing. Not checked: how the board powers the servo, sound and heat in a closed box.

### Made to order, and prices (Dr. O, 2026-12-25)

- **Made to order, her answer for the store:** work on a robot starts once the order is placed. A robot order takes 2 to 4 weeks before shipping (shipping, not delivery).
- **The mini robots can cost less than the full-size ones, depending on print time.** Work out each mini's price from its real print hours, filament and parts, plus the time to put it together, once it is drawn. 
- **Prices, decided by Dr. O, 2026-12-25, all made to order:** the twins $800 each, or both for $1,500. The full-size dogs $1,200 each, or all three for $3,000, with their bowls and food. The minis $450 each, with food; orders open since 2026-12-25 (Dr. O). Food can be bought on its own (prices not set). Toys and bows are not decided.
- **Dr. O, 2026-12-25: the robots are ready to sell.** The store has an order panel, `SALE` in `etl-robot-store.html`: what comes with each robot, and an order form that emails Dr. O. It takes no payment. More than one order means more printers (Dr. O), so 2 to 4 weeks stays.

### The dogs' digital pantry (Dr. O's idea, 2026-12-25, not built)

- **What it is:** a code reader goes on the dog's paw. When somebody buys a dinner, the dog scans the box, and the dog keeps a digital pantry of the food it has.
- **Two scans (Dr. O, 2026-12-25):** the box when it is bought, so the dinner goes in the pantry, and the dinner itself when it goes in the bowl, so the dog knows what it is having. The dinners drawn so far (v2) have no code on them.
- **Reader Dr. O found:** Hubceuo GM861, round steel, fits a 25 mm opening, white light ring, five colored wires in the listing's photo, $19.31. **Ordered by Dr. O, 2026-12-25, one, due Thursday, January 14.** Not tested. From the maker's manual (Hangzhou Grow, V1.2.4, July 2025): **3.3V only, never 5V**, 70 mA at most; 28 mm across the front, 25 mm thread, 15 mm tall, plus room for the plug and wires; 6 pin SH1.0 plug; reads from 5 to 30 cm; white ring when on, green when it reads a code. The manual says the wire colors do not tell you which wire is which, so go by the pin number, and plug or unplug it only with the power off. The order picture shows a small white plug on the far end of the cable; what kind it is is not known yet.
- **Mounting, decided by Dr. O, 2026-12-25: no cutting.** The hole for the reader is printed into the paw, and a 3D printed bezel hides the edge of the hole. For Reggie that means one new front leg, printed with the hole in it; his other three legs stay. In his leg files the front paw is 62 mm wide at its widest and about 30 mm tall before it narrows into the leg, and the GM861's front is 28 mm across. Draw the hole after the reader is in hand and measured. (Changed the same day: see Reggie's two new front legs, below.)
- **A spare choice, not ordered:** Waveshare Barcode Scanner Module (D), 3.3V, $24.99 on Waveshare's own page. Light is blue when ready and green when it reads. Waveshare lists two cables in the package, one with a header and one without. Its size is not known, so the hole may differ.
- **Where it goes, Dr. O, 2026-12-25:** on the front of the ankle, just above the toes, on one front leg, the same on all three dogs. Reggie's leg is about 46 mm wide there.
- **Not worked out yet:** the code on each box, and the pantry itself.

### Reggie's two new front legs, version 2 (Dr. O's design, 2026-12-25, drawn, not printed; Reggie now uses version 6, see Chapter 11)

Dr. O: *"the very top of the leg where the extra is shown in my photo is where the leg is the weakest. The extra robot parts will strengthen the leg."*

- **Why the metal is at the top:** measured in the leg files now printed, the wall in the top 8 mm (5/16 inch) is only about 1.5 to 1.7 mm thick, about half of what it is lower down, and it is open or broken into pieces at many heights. Below that it is a little over 3 mm. Dr. O's photo of the printed leg shows the same holes and ragged edge.
- **The new top:** a closed band all the way round, 3.0 mm thick at the edge and mostly 4.7 mm below it, in the regular fur colors. The metal joint sits on that band and is set into it. The metal is extra: the band does not count on it, because shiny metal filament may not hold between layers as well as regular PLA.
- **One piece:** the barrel and disc print in the same job as the leg, as a fourth color (black, tan, brown, metal). There are no metal pieces, screws or nuts to come off, which is what version 1 had. The bolt heads are only shapes.
- **By calculation, same push on old and new, fur colors only, solid plastic:** the highest stress is about a quarter for a sideways push on the whole edge, and about a quarter to 40 percent for a thumb pushing the edge in. A calculation is not a test of a printed leg.
- **Files:** `3D_printer_files/3mf/reggie_front_legs_v2`. 1 is the left leg, 2 the right leg, 4 the right foot. The pictures are in the same folder, and the scripts are in `3D_printer_files/scripts/reggie_front_legs_v2`.
- **Plain left foot, no reader, for the gift Reggie (2026-12-25, drawn, not printed):** file 5, `5_Reggie_front_left_foot_plain_v1`. It goes on left leg v4 with the same 2 screws, 2 lock nuts and rubber pad as the other feet. 62 x 94 x 61 mm (2 7/16 x 3 11/16 x 2 3/8 inches), about 58 g with supports. Print it sole down like the right foot, 4 walls and 40% infill set by hand. A low lip at the front of its ankle fills the slit that leg v4 was given for the reader's ring. It uses black, tan and brown only.
- **DO NOT PRINT YET:** file 3 in that folder (the reader foot) and file 6 in the version 1 folder (the bezel; it prints in copper now, whatever its file name says). They wait for the reader, due January 14. Try the reader in file 7 of the version 1 folder first (one notch 25.3 mm, two notches 25.6 mm, three notches 26.0 mm) and measure its nut.
- **DO NOT PRINT, replaced:** in `reggie_front_legs_v1`, files 1 and 2 (legs), 3 (reader foot), 4 (right foot) and 5 (metal pieces). Do not mix version 1 and version 2 legs and feet.
- **Printing the legs:** upside down, the top edge on the bed. 0.2 mm layers, supports from the bed only, 5 mm brim. **Set 4 walls and 40% infill by hand for every leg and foot. The files do not carry those settings.** Feet print sole down, supports from the bed only. Pick copper for the color called metal.
- **Size and weight:** legs about 63 to 65 x 74 x 126 mm (2 1/2 x 2 15/16 x 5 inches), feet about 62 x 94 x 60 mm (2 7/16 x 3 11/16 x 2 3/8 inches). About 120 g of filament for each leg, 66 g for the reader foot and 58 g for the right foot, supports included, not counting what color changes waste.
- **Front legs v6, left paw v3, right paw v4, color change only (Dr. O, 2026-12-28):** most of the cocoa brown at the top, less as it gets lower, because the brown is nearly gone. Painted brown went from about 210 to 93 square cm over the four pieces. Legs and paws are black, brown and oak: black took over most of the lower brown (Dr. O). Do not print legs v5, left paw v2 or right paw v3, which have no brown. The shapes are the same as legs v4, left paw v1 and right paw v2. Drawn, not printed. The brown that arrived was PETG and is going back. Print file 04 in another color, so it does not use the last of the brown.
- **Ankle joint too tight, 2026-12-29:** legs v6, left paw v3 and right paw v4 were printed, 0.28 mm layers, and Dr. O reports the paws do not slide onto the legs. The drawn shapes slide together with almost no overlap, and the drawn gap is only 0.25 mm all round on a joint tilted 21 degrees from the way both pieces print. That the gap is too small for a real print is the likely cause, not proven. A paw that slides on settles it.
- **It fits, 2026-12-29:** the printed left paw v3 went onto left leg v6, snug, once Dr. O lined it up exactly. So the 0.25 mm gap works but is tight. The looser paws below are spares, only for a paw that will not go on.
- **Inside rings v7 and copper bands v1 (Dr. O, 2026-12-29, drawn, not printed):** the original V1 rings do not fit, except the bottom one on the middle torso; the top one is as wide as the outside of the torso. All six were redrawn from the printed body files with half a millimeter of room, one side sized for each piece. Files: `14_Reggie_front_inside_rings_ANY_v7`, `15_Reggie_rear_inside_rings_ANY_v7` (any color, hidden), `18_Reggie_front_and_back_leg_bands_Co_v1`, `19_Reggie_rear_seam_band_Co_v1` (copper). Print 14 and 15 and try them before any copper. The side that printed on the bed goes into the middle torso (body rings) or into the leg (leg rings). Leg rings have small nicks on the body side: 1 is left, 2 is right. The bands are open hoops, opening at the belly, or facing the other leg.
- **Decided by Dr. O, 2026-12-29: the inside rings are glued, the copper is screwed on, and all four legs get a copper cuff like the tail's.** Dr. O caught that the copper should be wider than the inside rings, so no screw goes through a ring. The v1 copper files (`18_..._Co_v1`, `19_..._Co_v1`) are replaced, do not print them. The rings 14 and 15 v7 do not change.
- **Copper bands and leg cuffs v2 (drawn, not printed):** `18_Reggie_front_seam_band_Co_v2`, `19_Reggie_rear_seam_band_and_front_leg_cuffs_Co_v2`, `20_Reggie_back_leg_cuffs_Co_v2`. About 30 mm wide, about 290 g of copper in all. The front band is stepped round the neck strap, the shoulders and the battery cover (17). The front leg cuffs open round the copper arm and elbow. Checked in the drawing: touches nothing, including the tail joint and the battery cover. File 18 needs supports from the bed only, 19 and 20 need none.
- **Copper screws:** 58 M3x10 low round (12 in each body band, 10 in each back leg cuff, 7 in each front leg cuff), 3/32 bit through the holes in the copper. Body wall at the screws measures about 2.3 to 5 mm. Tips come out about 3 mm at most inside. This replaces the 34 M3x16.
- **Before any glue:** the arm nuts, neck parts, tail nut holders and wires go in first. After gluing, the battery opening is the way in.
- **Looser paws, left v4 and right v5 (drawn, not printed):** the socket is 0.3 mm wider all round, so the gap is 0.55 mm. The fur, the colors, the screw holes and the plastic under the screw heads (1.1 to 1.3 mm at the thinnest, as before) are the same. They go on legs v6, so the legs are not printed again. For Biscuit, Mochi and any new leg, draw this joint with 0.5 mm or more.
- **Fits joining ring v6 only** (`3_Reggie_body_ring_legs_all_four_v6`), not the older rings that were thrown out.
- **Hardware for both legs:** 4 M3 x 10 mm screws with low round heads, 4 M3 nylon insert lock nuts (5.5 mm across, 4 mm tall), 2 small hook and loop straps 10 mm (3/8 inch) wide or less, and 4 round stick-on rubber pads 40 mm (1 1/2 inch) wide and 1.6 mm (1/16 inch) thick. No glue and no soldering.
- **Nuts first:** each leg has two small windows low on its collar. Push a lock nut in through the window, nylon side facing in, then sideways past a small bump until it sits behind the screw hole. Turn the leg over and shake it. If a nut falls out, stop. Once the foot is on, it covers the windows, and the nut is meant to stay in even if its screw comes out.
- **Foot on:** slide it straight on, then drive both screws until the heads are down in their holes. The last turns are stiff: that is the nylon holding the screw. The screw ends behind a printed wall, away from the wire.
- **Reader wire:** there is a post inside the reader foot and one inside each leg. Put a strap behind the post and close it round the wire, clear of the screws. Power off before plugging in or unplugging.
- **Pads:** one flat in the middle of each of his four soles, all the same thickness, so he stands level. Do not use smaller pads: they are a choking hazard. The soles have no recess, because it would thin the sole and need support in it.
- **Before he goes near anyone:** tug and twist every joint hard. Nothing may move, click or come loose.
- **Whenever a foot comes off:** children out of the room first. Count 4 screws and 4 nuts out, and 4 and 4 back in. Use a new lock nut if a screw ever turns in easily with fingers.
- **Using him:** do not sit or lean on him, keep him on the floor around small children, and he is not for children under 3.
- **The side arm and upper disc:** not in the leg print. A leg prints standing on its top edge, so a slim 45 mm arm past that edge could not print there, and it could snap or pinch. They fit better in the print of the front body, flat against his side, lined up with the short stub on the leg. That would be a new front file, v11. **v10 has no arm, so hold v10 if the arm is wanted.** Dr. O decides.
- **Back legs:** the files of the two back legs have the same fault, measured 2026-12-25: open places from 1 to 7 mm down on the left and 3 to 7 mm down on the right, and a wall mostly 1.2 to 3.1 mm thick there. From 9 mm down it is about 3.5 mm. They have not been redrawn.
- **Not checked:** nothing is printed. The fit on the ring and body, how well copper holds to the fur colors, the reader, its nut and its plug, and how flat the back soles are. A computer check can miss things, so have somebody qualified look at him before children use him.

### Robot food: Dr. O's plan (from Dr. O's document of 2026-12-25)

Ideas and design decisions are Dr. O's. Nothing in this section is built yet.

**Rule for every dog: no purchase pressure.** A dog may only ask for food marked Owned in its pantry. It never asks anyone to buy, never sounds let down about something missing, never mentions a collection the household does not own, never repeats a request for something that is not available, and never uses affection to get someone to spend. Asked about a food that is not owned, it answers neutrally. This goes in every dog's prompt and gets a test when the pantry is built.

**The pantry keeps three states for each food**

- **Owned:** scanned when bought. Keeps the name, collection, season and the dog's own preference.
- **Served:** scanned again when it goes in the bowl. The dog answers in its own voice.
- **Stored:** owned, and back in its box.

**Favorites:** Reggie, birthday cake and pizza. Biscuit, biscuits and gravy. Mochi, pizza and burgers.

**Boxes drawn in the concept pictures:** Biscuits & Gravy, Birthday Cake, Pumpkin Patch, Pizza Party, Burger Bites, Chicken & Waffles, Sunday Brunch, Sweet Potato Pie, Treat Time Tacos.

**Everyday line:** Robo Crunch (classic kibble), Byte-Sized Bites (training treats), Mystery Meat (Reggie's signature food), Biscuit's Breakfast, Mochi Munchies, Pup Pops (frozen treats), Sunday Supper, Birthday Bites.

**Collections:** Everyday Crunch, Valentine's Sweethearts, Lucky Pup, Easter Bunny Bites, Summer Scoops, Pumpkin Patch, Halloween Boo Bites, Thanksgiving Feast, Christmas Cookie Crunch, Birthday Party Mix.

**Pizza Party, what the dogs say (Dr. O's script)**

- Reggie: "PIZZA?! OH WOW! OH WOW! I LOVE PIZZA! YOU PICKED PIZZA! YOU'RE MY NEW BEST FRIEND!"
- Mochi, British accent: "Pizza." Pause. "Excellent."
- Biscuit, Southern drawl: "Pizza? Oh, heavens, sugar. I couldn't possibly!" Pause. "Although... if nobody's watching..." Whispers. "Just a little corner piece. And we shall never speak of this again."

**More ideas in the document:** the bowl senses what is in it; reactions that change from the first time to the third time to "we haven't had this in weeks"; a second scan within 30 seconds makes a combo meal; food inserts that swap in one bowl (v2 already works this way); rare surprises for a certain dog, food and day.

**Not decided:** whether dogs in one house share a preference list; how Biscuit knows which bow is on; codes or tap tags. The reader on order reads codes, its light is white when on and green when it reads, and the document asks for blue.

**Boxes, now printed with opening lids (Dr. O, 2026-12-25; see Food boxes above). The earlier plan, 2026-12-25:** plastic, so they last; bought clear or white boxes with Dr. O's own waterproof stickers, not printed, so the printer is free for the dogs. They must stack, fit on a shelf and be easy to recognize. Best match found so far, not bought or measured: Sterilite Small FlipTop, item 18038612, clear, lid attached by a hinge, made to stack, sold 12 to a case, 7 5/8 x 6 1/2 x 4 1/2 inches outside. The maker's page does not give the inside size. The v2 dinners are 6.35 inches across and up to about 2 3/4 inches tall, so they probably do not fit lying flat. Measure a real box first, then make the kibble bed and bowl a little smaller. The treats keep their size, because the ball has to stay at least 50 mm across.

**Feeding the dogs in the 3D store (Dr. O's idea, 2026-12-25, built):** the food boxes stand on shelves behind the dogs, samples sit on a low shelf in front with signs, and each dog has a bowl with its name (Mochi blue, Biscuit orange, Reggie green). A visitor picks up a sample with the mouse or a finger, drops it in a bowl, and that dog reacts out loud and in words. The big dogs stand on turf like their minis, and the minis have their own stage (see below). The pizza lines are Dr. O's script. The lines for the other nine foods are drafts for Dr. O to change; they are in `netlify/functions/_dog-food-lines.js` and in `DOG_FOOD` in `etl-robot-store.html`, and the two must match. The dogs, big and mini, are Dr. O's own Meshy models (`Biscuit_store_v1.glb`, `Reggie_store_v2.glb` which is v1 without the loose screwdriver, `Mochi_store_v1.glb`, and a light `_mini_store_v1.glb` of each for the minis and for phones). The Pizza Party, Burger Bites and Chicken & Waffles boxes carry Dr. O's box art with the scrambled small print replaced; the paw stands where the scan code goes. The pizza, burger, biscuit, waffle, chicken, cake, steak, hot dog, dog biscuit and taco are Dr. O's Meshy foods (`*_food_store_v1.glb`, the taco `Taco_food_store_v2.glb`; full-size originals are in Dr. O's Dog Food folder). For printing, the minis' food is the same food made smaller (Dr. O, 2026-12-25). Dr. O makes each food once in Meshy, for the store and for printing, four colors at most.

**In the 3D store (Dr. O, 2026-12-25):** everything designed here is meant to go in the Almost Human Store, https://emerging-tech-lab.com/etl-robot-store (`etl-robot-store.html`). The dogs are already there, in the K9 Command Center on the ground floor. Dr. O put the twins and the full-size dogs up for sale, made to order, on 2026-12-25. Anything for children needs its safety testing first.

### The twins' food and care package: Dr. O's plan (2026-12-31)

Ideas and design decisions are Dr. O's.

**Built 2026-12-31, on the twin control page (`al-panel/twin-control.html`):** Daily care (what each twin is wearing and holding, something just about each one, news for both) and the pantry (the food they own, given to them, or back in its box). No scan code for the twins, because they can be told. The no purchase pressure rule above holds for them too.

**Why:** the twins can sit at the dinner table with their humans and pretend to eat. They already have tea parties.

**What robot food is, in Dr. O's words, and what the twins say:** visually appealing, fun, never tastes bad, and robot kids love to eat it, especially when they get to choose which one.

**How it looks (not made yet):**

- It must look different from human food, and different from the robot dog food.
- It looks something like human food, with a robotic twist.
- It is for adults who take care of their twins, not for children.

**The care package (not made yet):** it comes when you get your robot, and it includes a card on how to care for your robot.

**The first nine foods, named by Dr. O, 2026-12-31:** Spaghetti & Bolts, PB&Circuit, Banana Bytes, Veggie Bots, Mac & Bolts, Hot Dog Bot, Samosa Surge, Ramen Reboot, Rice Bot. They are in the pantry on the twin control page as pictures to tap, cut from Dr. O's own pictures (`al-panel/images/twin-food`): the box is shut in the pantry and open while the twins have it. The box for typing any other food stays.

**Holiday foods and such later (Dr. O).** Each needs its name and two pictures, box shut and box open, and goes on a new shelf in `SHELVES` in `twin-control.html`. The twins hear of a food only once it is in their pantry.

**Not decided:** what else goes in the care package, and the words on the card.

## The minis' stage in the 3D store (Dr. O, 2026-12-25)

Dr. O: "they're hiding in the corner" and "CELEBRATE THEM!!" The mini robot dogs stand on their own lit stage in the open floor, the first thing people see coming in from the lobby, with an arch of lights, a big sign and $450 each. The bouncing ball came out the same day (Dr. O).

## Bring Your Treasures to Life (Dr. O, 2026-12-25)

Dr. O, 2026-12-25: this can be advertised as a real business now, because there are several: Christmas Bear, Yoda, Princess, Puppy and Mayan Man. A person's own treasure gets a voice, a personality and a small round board.

- **In the store:** the "Your treasures" tab on the order panel. Address for an ad: emerging-tech-lab.com/bring-your-treasures-to-life opens it directly. It asks for a quote. **Price: not decided.**
- **Shown now:** Christmas Bear, Mayan Man, Princess and Puppy. Princess and Puppy were business: sold and delivered to a paying customer (Dr. O, 2026-12-25). The customer's names and story are never shown.
- **Not shown yet:** Yoda is another company's character, so he stays out of ads until the lawyer has been asked.

## The Rising Sun magician lamp (Dr. O's idea, 2026-12-25, to brainstorm)

A lamp with a magician inside, to honor a new series. The magician belongs to the Rising Sun line but **is not one of the fairies**: the Court stays at seven.

- It asks for a name and an age first, so its answers suit the age.
- It glows and pulses, and wakes at 6:30 as a rising sun.
- **The first one is built** (Dr. O's photos, 2026-12-25): a glowing globe on a round black base with two white bands, a copper star on the front and speaker holes, with a cord. The Wizarding Orb's file says a touch on the star wakes it.
- **The HP Professor was only for Dr. O's family** and is not for sale. The lamp that is sold needs a magician of Dr. O's own: no Hogwarts, no Harry Potter names, no sorting into houses. Dr. O's rule stays: never dark, never against God.
- Before one is sold for children: ask the lawyer about children's privacy (a name, an age and a voice), and do the safety testing.
- **To decide:** the magician's name and voice, whether the wake time can be changed, the price, and which series it honors and how that may be said.

## Talking Pet Collar: the first one is built and works (Dr. O, 2026-12-25)

Made by Dr. O on the night of 2026-12-24. **It works.** It is **4.5 in (114 mm) long, too big for Cupcake.** The next one needs to be smaller.

- **To measure first:** Cupcake's neck, and the length, width and thickness of each part inside, so it is clear which part sets the size.
- **To decide:** whether this first size is also kept for bigger dogs.

## Boxes for the Rising Sun Court lamps and candles (Dr. O, 2026-12-25)

Dr. O, 2026-12-25: the lamps and candles can now be made. What is missing is boxes to put them in and deliver them.

- **Lamp size:** the globe was designed 144 mm across (5.7 in). The whole lamp, judged from Dr. O's photo only, is about 220 mm tall (8.7 in). **Measure a finished one before any box is made or bought.**
- **Candle size:** not measured yet.
- **Suggested, not decided:** two boxes. A gift box with the Court's art that the customer keeps, and a plain shipping carton around it with about 2 inches of padding on every side. That makes the lamp's carton about 10 x 10 x 13 in, to check after measuring.
- **In the box, suggested:** the lamp or candle, its cord, a card with its character's portrait and story (Dr. O's own idea for the candles), and a one-page start guide in print.
- Do a drop test with a packed box before the first one is mailed.

## The Sphere, its own line (Dr. O's idea, 2026-12-25, to brainstorm)

The globe that houses the HP Professor can house anyone. Suggestions to start from, none decided: a storyteller for bedtime, a grandparent's My Echo (with that family's permission), a Good Company friend, a teacher or a study helper, or a character made to order. **To decide:** who comes first, one size or two, colors, the price, and whether the magician lamp belongs to this line, the Rising Sun line, or both.
