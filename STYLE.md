# Our style rules

Format: 1080 x 1920 (9:16), 30 frames per second.

These are our rules, informed by 2 reference videos (177 s and 94 s).
We make our own models, layouts, colours and text.

## 1. Camera

Angle = degrees the camera looks down from level. Turn = degrees away from a straight front view.
Lens: 55 degrees vertical field of view.

| Shot | Angle down | Turn | Camera height | Distance | Subject fills |
|---|---|---|---|---|---|
| Wide (place) | 20 | 30 | 0.6 x scene width | 1.5 x scene width | 90-100% of frame width |
| Main (explain a part) | 35 | 35 | 1.4 x subject height | 2.5 x subject height | 70-85% of frame width |
| Cutaway (underground, underwater) | 10 | 25 | waterline at 25-35% from top | 2 x depth shown | ground layers in bottom 25-35% |
| Person | 8 | 0-30 | 1.5 m | 4 m full body, 1.5 m close | 65% / 90% of frame height |
| Map or globe | 90 | 0 | n/a | route fits the frame | 70-90% of frame |

- Horizon, when visible: 15-30% from the top.
- Subject centre: 40-55% from the top.
- Camera roll: 0 degrees.

## 2. Light

- 1 sun: 50 degrees above the horizon, 35 degrees to the right of the camera.
- Sun angular size: 5 degrees (shadow edges blur over 2-5% of the shadow length).
- Sky fill: from all directions, 40% of sun strength. Colour #BFD4E8.
- Sun colour: #FFF1DC.
- Shadow brightness: 40-50% of the lit side.
- Picture brightness (0-255): darkest 5% near 40, middle near 110, brightest 5% near 185-220.
- Underwater: visibility fades 50% over each 1 subject height of depth.

## 3. Five main colours

| Use | Code | Share of frame |
|---|---|---|
| Water | #3F9C96 | 30% |
| Deep water, shade, dark background | #14485E | 20% |
| Earth and structures in shade | #6B5747 | 20% |
| Sand, ground, concrete | #D9CBA8 | 22% |
| Accent: the 1 thing being explained | #E2641E | 8% maximum |

Extra, not counted: sky #9DBFDD, text #FFFFFF.

## 4. How fast things move

Speeds are percent of frame width per second.

| Movement | Speed or time |
|---|---|
| Camera drift while explaining | pan 1-10 %/s, zoom 0-6 %/s |
| Camera move to a new view | peak 25-60 %/s, lasts 0.6-1.5 s |
| Large zoom (city to globe) | 1.0-1.5 s |
| Object built or placed | 2-6 s |
| Long sinking or drilling | 6-10 s |
| Label or arrow appears | 0.3 s |
| Still frame | never longer than 0.5 s |

- Every camera move eases in and out over 0.3 s.
- 1 main action at a time.

## 5. How shots start and end

- Shot length: 4-10 s.
- Default: no cut. The camera travels from one view to the next in 0.6-1.5 s.
- Other joins: pass through a wall or water surface in 0.4-0.6 s.
- Hard cuts: 1 per 60 s maximum.
- Video start: subject fully visible on frame 1, camera already moving. No fade.
- Shot end: the camera slows to 5 %/s or less, but does not stop.
- Video end: 2-3 s pull back or rise to the whole scene. No fade to black.

## 6. Text

- Captions: 1-5 words, centred, 65% from the top, height 2.5% of frame height.
- White, with the current word in #E2641E. Soft dark shadow.
- Object label: 1-2 words, on the object, 1.5-3 s.

## How these numbers were found

| Value | Method | Accuracy |
|---|---|---|
| Camera speeds | Pixel tracking on six 3 s clips at 10 frames per second | Approximate; moving water and objects affect it |
| Brightness, reference colours | Computed from one frame every 2 s | Measured; captions included |
| Camera angle, distance, light | Judged by eye from frames | Estimates; adjust after test renders |
| Object times, shot lengths, cuts | Read from timestamps | Within about 2 s; cut times within 0.2 s |

Reference colours measured (for comparison only):
- Video 1: #62928B, #6E6257, #165163, #92AFBC, #4D3F34
- Video 2: #948368, #5B3E22, #736144, #2D3125, #445658

The five colours, sun settings and text rules above are our own choices.
