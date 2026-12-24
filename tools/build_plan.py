"""Builds the Drop50 v2 program and trainer-led workout schedule."""
import json, sys

OUT = sys.argv[1]

# basis: each = per dumbbell, single = one dumbbell, total = stack/plates, added = load added to bodyweight
EX = [
  # slot A — squat pattern
  dict(id="leg_press", name="Leg press", slot="A", basis="total", inc=10, frames=3,
       cues=["Feet shoulder-width, mid-platform; brace into the back pad.", "Lower until hips are about to curl off the pad.", "Drive through the whole foot; stop just short of locking the knees."],
       mistake="Pelvis rolling off the pad at the bottom."),
  dict(id="hack_squat", name="Hack squat", slot="A", basis="total", inc=10, frames=2, unit_note="plates added",
       cues=["Shoulders and back flat on the pad, feet mid-platform.", "Sit straight down, knees tracking over toes.", "Stand by pushing the floor away; keep hips on the pad."],
       mistake="Heels lifting or knees caving in on the way up."),
  dict(id="split_squat", name="Dumbbell split squat", slot="A", basis="each", inc=5, uni=True, frames=3,
       cues=["Long stance, feet on two separate tracks.", "Drop the back knee straight down; front knee over toes.", "Push through the front foot. Do all reps, then switch legs."],
       mistake="Narrow tightrope stance that kills balance."),
  dict(id="goblet_squat", name="Goblet squat", slot="A", basis="single", inc=5, frames=3, swap_only=True,
       cues=["Hold the dumbbell tight to your chest and brace.", "Sit between your hips, knees tracking over toes.", "Stand tall without letting the chest drop."],
       mistake="Heels lifting or knees collapsing inward."),
  # slot B — hinge pattern
  dict(id="romanian_deadlift", name="Dumbbell Romanian deadlift", slot="B", basis="each", inc=5, frames=3,
       cues=["Soft knees, brace, dumbbells against your thighs.", "Push hips back until you feel a strong hamstring stretch.", "Stand by driving the hips forward; squeeze glutes at the top."],
       mistake="Rounding the back to reach lower."),
  dict(id="hip_thrust", name="Barbell hip thrust", slot="B", basis="total", inc=10, frames=2,
       cues=["Upper back on the bench edge, bar padded over the hips.", "Tuck the chin and ribs; drive through the heels.", "Lock out with glutes, pause one second, lower under control."],
       mistake="Arching the lower back instead of extending the hips."),
  dict(id="back_extension", name="45° back extension", slot="B", basis="added", inc=5, frames=2,
       cues=["Pad just below the hip crease so you can hinge freely.", "Hinge down with a long spine; hold a plate to add load.", "Rise until body is in a straight line — no hyperextending."],
       mistake="Swinging up past straight and cranking the low back."),
  # slot C — vertical push
  dict(id="dumbbell_overhead_press", name="Seated dumbbell press", slot="C", basis="each", inc=5, frames=3,
       cues=["Bench upright, wrists stacked over elbows.", "Brace ribs down before every rep.", "Press up and slightly in; lower to ear level."],
       mistake="Arching back so it turns into an incline press."),
  dict(id="machine_shoulder_press", name="Machine shoulder press", slot="C", basis="total", inc=10, frames=2,
       cues=["Set the seat so handles start at shoulder height.", "Back flat on the pad, core braced.", "Press without shrugging; control the return."],
       mistake="Seat too low, which pinches the shoulders."),
  dict(id="arnold_press", name="Arnold press", slot="C", basis="each", inc=5, frames=2,
       cues=["Start palms facing you at chin height.", "Rotate palms forward as you press up.", "Reverse the rotation on the way down."],
       mistake="Rushing the rotation and losing control at the top."),
  # slot D — horizontal push
  dict(id="dumbbell_bench_press", name="Dumbbell bench press", slot="D", basis="each", inc=5, frames=3,
       cues=["Shoulder blades back and down, feet planted.", "Lower to mid-chest, elbows about 45° from your body.", "Press up without bouncing."],
       mistake="Elbows flared straight out to the sides."),
  dict(id="incline_dumbbell_press", name="Incline dumbbell press", slot="D", basis="each", inc=5, frames=2,
       cues=["Bench at 30°, shoulder blades pinned.", "Lower to upper chest with forearms vertical.", "Press up and slightly together."],
       mistake="Bench too steep, turning it into a shoulder press."),
  dict(id="machine_chest_press", name="Machine chest press", slot="D", basis="total", inc=10, frames=2,
       cues=["Handles at mid-chest height.", "Shoulder blades back against the pad.", "Press out smoothly; let the stack touch down lightly."],
       mistake="Shoulders rolling forward off the pad."),
  # slot E — pull
  dict(id="lat_pulldown", name="Lat pulldown", slot="E", basis="total", inc=10, frames=3,
       cues=["Grip just outside shoulders, thighs locked under the pad.", "Drive elbows down to your sides, bar to upper chest.", "Let arms go long at the top without shrugging."],
       mistake="Leaning way back and swinging the weight."),
  dict(id="seated_cable_row", name="Seated cable row", slot="E", basis="total", inc=10, frames=3,
       cues=["Sit tall, slight knee bend.", "Pull elbows to your waist and pause.", "Reach forward under control without rounding."],
       mistake="Rocking the torso to move the stack."),
  dict(id="one_arm_dumbbell_row", name="One-arm dumbbell row", slot="E", basis="single", inc=5, uni=True, frames=2,
       cues=["Hand and knee on the bench, back flat.", "Pull the dumbbell toward your hip.", "Lower to a full stretch. All reps, then switch."],
       mistake="Twisting the torso to heave the weight."),
  dict(id="close_grip_pulldown", name="Close-grip pulldown", slot="E", basis="total", inc=10, frames=2, swap_only=True,
       cues=["Close or neutral grip, chest up.", "Pull to upper chest, elbows tight.", "Control the bar back up."],
       mistake="Pulling with the arms instead of the back."),
  # slot F — arms (biceps + triceps superset)
  dict(id="dumbbell_curl", name="Dumbbell curl", slot="F", arm="bi", basis="each", inc=5, frames=3,
       cues=["Stand tall, elbows pinned to your sides.", "Curl without letting the elbows drift forward.", "Lower all the way under control."],
       mistake="Rocking the torso for momentum."),
  dict(id="hammer_curl", name="Hammer curl", slot="F", arm="bi", basis="each", inc=5, frames=2,
       cues=["Palms facing each other the whole time.", "Elbows stay at your sides.", "Squeeze at the top, lower slowly."],
       mistake="Swinging the dumbbells up."),
  dict(id="incline_dumbbell_curl", name="Incline dumbbell curl", slot="F", arm="bi", basis="each", inc=5, frames=2,
       cues=["Bench at 45–60°, arms hanging straight down.", "Curl without moving the upper arm forward.", "Full stretch at the bottom of every rep."],
       mistake="Shoulders rolling forward to cheat the curl."),
  dict(id="rope_pushdown", name="Rope pushdown", slot="F", arm="tri", basis="total", inc=5, frames=2,
       cues=["Elbows pinned at your sides.", "Push down and spread the rope at the bottom.", "Control it back to 90° at the elbow."],
       mistake="Elbows flaring and shoulders taking over."),
  dict(id="overhead_rope_extension", name="Overhead rope extension", slot="F", arm="tri", basis="total", inc=5, frames=2,
       cues=["Face away from the cable, staggered stance.", "Elbows point forward, upper arms still.", "Extend fully overhead, then stretch back."],
       mistake="Elbows flaring wide."),
  dict(id="machine_dip", name="Machine dip", slot="F", arm="tri", basis="total", inc=10, frames=2,
       cues=["Sit tall, handles just below the chest.", "Press down until arms are straight.", "Return slowly to about 90° at the elbow."],
       mistake="Shrugging the shoulders up toward the ears."),
  dict(id="dumbbell_overhead_extension", name="Seated dumbbell overhead extension", slot="F", arm="tri", basis="single", inc=5, frames=2, swap_only=True,
       cues=["Sit tall, both hands cupping one dumbbell overhead.", "Lower it behind your head, elbows pointing up.", "Extend fully without flaring the elbows."],
       mistake="Elbows drifting wide and the low back arching."),
  # finishers (optional)
  dict(id="lateral_raise", name="Dumbbell lateral raise", slot="X", basis="each", inc=5, frames=3,
       cues=["Light dumbbells, soft elbows.", "Raise out and slightly forward to shoulder height.", "Lower slowly — no torso swing."],
       mistake="Shrugging or heaving with momentum."),
  dict(id="hamstring_curl", name="Seated hamstring curl", slot="X", basis="total", inc=10, frames=3,
       cues=["Line the machine pivot up with your knee.", "Hips stay down on the seat.", "Curl hard, return slowly."],
       mistake="Letting the stack crash between reps."),
]

GROUPS = {"legs": "Legs", "chest": "Chest", "back": "Back", "shoulders": "Shoulders", "biceps": "Biceps", "triceps": "Triceps", "core": "Core"}
GROUP_BY_SLOT = {"A": "legs", "B": "legs", "C": "shoulders", "D": "chest", "E": "back"}
for exercise in EX:
    if exercise["slot"] == "F":
        exercise["group"] = "biceps" if exercise["arm"] == "bi" else "triceps"
    elif exercise["slot"] == "X":
        exercise["group"] = "shoulders" if exercise["id"] == "lateral_raise" else "legs"
    else:
        exercise["group"] = GROUP_BY_SLOT[exercise["slot"]]

def library_exercise(id, name, group, slot, gear, basis, inc, cues, mistake, **extra):
    return dict(id=id, name=name, group=group, slot=slot, gear=gear, basis=basis, inc=inc,
                cues=cues, mistake=mistake, frames=0, **extra)

EX += [
    library_exercise("leg_extension", "Seated leg extension", "legs", "G", "Machine", "total", 5,
        ["Set the machine pivot near your knee and sit with your back against the pad.",
         "Extend your knees smoothly, then lower the pad under control."],
        "Kicking the weight up or letting the stack crash."),
    library_exercise("standing_barbell_shoulder_press", "Standing barbell shoulder press", "shoulders", "C", "Barbell", "total", 5,
        ["Stand with feet about hip-width and the bar at shoulder height.",
         "Brace your trunk, press overhead, then lower the bar under control."],
        "Leaning back excessively to move the bar."),
    library_exercise("chest_supported_machine_row", "Chest-supported machine row", "back", "E", "Machine", "total", 10,
        ["Set the chest pad and seat so your arms can reach the handles comfortably.",
         "Keep your chest supported as you pull the handles back, then reach forward under control."],
        "Lifting your chest from the pad or using momentum."),
    library_exercise("single_arm_dumbbell_curl", "Single-arm dumbbell curl", "biceps", "F", "Dumbbell", "single", 5,
        ["Stand tall with a dumbbell at your side and keep your upper arm near your torso.",
         "Curl smoothly with your palm facing up, then lower under control. Complete all reps on each side."],
        "Swinging your body or lifting the elbow to raise the weight.", arm="bi", uni=True),
    library_exercise("pendulum_squat", "Pendulum squat", "legs", "A", "Machine", "total", 10,
        ["Set your shoulders under the pads and keep your back against the support.",
         "Keep your feet planted as you lower under control, then press through the whole foot."],
        "Letting your heels lift or pelvis roll away from the pad."),
    library_exercise("pec_deck_fly", "Pec deck chest fly", "chest", "G", "Machine", "total", 5,
        ["Set the seat so handles are near chest height and keep your back against the pad.",
         "Bring the handles together with a soft elbow bend, then open under control."],
        "Forcing the handles behind a comfortable shoulder range."),
    library_exercise("single_arm_cable_pushdown", "Single-arm cable pushdown", "triceps", "F", "Cable", "single", 5,
        ["Face the cable and hold a single handle with your elbow near your side.",
         "Extend your elbow smoothly, then return under control. Complete all reps on each side."],
        "Moving the shoulder or swinging the torso to push the weight.", arm="tri", uni=True),
    library_exercise("barbell_bench_press", "Barbell bench press", "chest", "D", "Barbell", "total", 5,
        ["Set the rack safeties or use a spotter. Plant both feet and pull your shoulder blades back.",
         "Lower the bar to your lower chest with wrists stacked over elbows.",
         "Press the bar back up over your shoulders. Count the bar and plates in your logged weight."],
        "Bouncing the bar off your chest or lifting your hips."),
    library_exercise("dumbbell_floor_press", "Dumbbell floor press", "chest", "D", "Dumbbell", "each", 5,
        ["Lie faceup with knees bent and feet planted.", "Lower until upper arms touch the floor gently.",
         "Pause, then press with wrists stacked above elbows."], "Dropping your elbows onto the floor."),
    library_exercise("dumbbell_fly", "Dumbbell chest fly", "chest", "G", "Dumbbell", "each", 2.5,
        ["Lie on a flat bench with dumbbells above your chest and elbows slightly bent.",
         "Open your arms until you feel a chest stretch, then bring them back together."],
        "Lowering beyond a comfortable range or turning it into a press."),
    library_exercise("kettlebell_floor_press", "Single-arm kettlebell floor press", "chest", "D", "Kettlebell", "single", 5,
        ["Lie faceup, grip the bell firmly, and keep your wrist straight.",
         "Lower until the upper arm touches lightly, then press. Do all reps, then switch."],
        "Letting the bell pull your wrist back.", uni=True),
    library_exercise("dumbbell_reverse_lunge", "Dumbbell reverse lunge", "legs", "A", "Dumbbell", "each", 5,
        ["Hold the dumbbells at your sides and take a controlled step back.",
         "Lower the back knee, then drive through the front foot to stand."],
        "Pushing off the back foot instead of loading the front leg.", uni=True),
    library_exercise("dumbbell_calf_raise", "Standing dumbbell calf raise", "legs", "G", "Dumbbell", "each", 5,
        ["Stand tall with dumbbells at your sides.", "Lift both heels, pause at the top, then lower slowly."],
        "Bouncing through short reps."),
    library_exercise("kettlebell_goblet_squat", "Kettlebell goblet squat", "legs", "A", "Kettlebell", "single", 5,
        ["Hold the bell close to your chest and brace.", "Sit between your hips, keeping knees over toes.",
         "Push through the whole foot to stand."], "Letting the heels lift."),
    library_exercise("kettlebell_deadlift", "Kettlebell deadlift", "legs", "B", "Kettlebell", "single", 5,
        ["Set the bell between your feet. Hinge at the hips and bend the knees enough to reach.",
         "Brace, stand tall, then hinge to lower the bell to the floor."], "Rounding your back to reach the bell."),
    library_exercise("chest_supported_dumbbell_row", "Chest-supported dumbbell row", "back", "E", "Dumbbell", "each", 5,
        ["Lie chest-down on an incline bench with feet planted.",
         "Pull your elbows back, pause, then let the dumbbells lower under control."],
        "Lifting your chest off the bench or shrugging."),
    library_exercise("kettlebell_row", "One-arm kettlebell row", "back", "E", "Kettlebell", "single", 5,
        ["Brace your free hand on a bench and hinge with a flat back.",
         "Pull the bell toward your hip, then lower slowly. Do all reps, then switch."],
        "Rotating your torso to move the bell.", uni=True),
    library_exercise("dumbbell_reverse_fly", "Dumbbell reverse fly", "shoulders", "H", "Dumbbell", "each", 2.5,
        ["Hinge forward with a long spine and a soft bend in your elbows.",
         "Lift both arms out to your sides, then lower under control."], "Shrugging or using momentum."),
    library_exercise("kettlebell_overhead_press", "Single-arm kettlebell press", "shoulders", "C", "Kettlebell", "single", 5,
        ["Start with the bell supported at the shoulder and your wrist straight.",
         "Brace with ribs down, press overhead, then lower to the rack position. Switch sides after all reps."],
        "Leaning back or sideways as you press.", uni=True),
    library_exercise("dumbbell_concentration_curl", "Dumbbell concentration curl", "biceps", "F", "Dumbbell", "single", 2.5,
        ["Sit and brace the back of your upper arm against your inner thigh.",
         "Curl smoothly and lower fully. Do all reps, then switch."], "Moving your shoulder to help lift the weight.", arm="bi", uni=True),
    library_exercise("dumbbell_skull_crusher", "Lying dumbbell triceps extension", "triceps", "F", "Dumbbell", "each", 2.5,
        ["Lie on a bench with dumbbells above your shoulders and palms facing in.",
         "Bend at the elbows to lower the dumbbells beside your head, then extend."],
        "Letting your upper arms swing or elbows flare.", arm="tri"),
    library_exercise("kettlebell_curl", "Two-hand kettlebell curl", "biceps", "F", "Kettlebell", "single", 5,
        ["Stand tall and hold the bell by both horns.", "Curl without moving your upper arms, then lower slowly."],
        "Leaning back to start the rep.", arm="bi"),
    library_exercise("kettlebell_overhead_extension", "Kettlebell overhead triceps extension", "triceps", "F", "Kettlebell", "single", 5,
        ["Hold the bell by the horns with both hands, then press it overhead.",
         "Keep your ribs down and bend at the elbows to lower behind your head. Extend smoothly."],
        "Arching your back or widening your elbows.", arm="tri"),
]

# Exercises shown with 3D male demos (tools/render_3d.js). "sec" sets are timed holds.
def hold(lo, hi):
    return [dict(min=lo, max=hi, rir=2, sec=True) for _ in range(3)]

EX += [
    library_exercise("dead_bug", "Dead bug", "core", "I", "Bodyweight", "added", 5,
        ["Lie on your back with arms straight up, hips and knees bent to 90°.",
         "Press your lower back into the floor and lower the opposite arm and leg.",
         "Return and switch sides without letting your back lift."],
        "Lower back arching off the floor.", uni=True),
    library_exercise("front_plank", "Front plank", "core", "I", "Bodyweight", "added", 5,
        ["Forearms on the floor, elbows under your shoulders, legs straight.",
         "Squeeze your glutes, brace your stomach and keep a straight line from head to heels."],
        "Hips sagging or piking up.", presc=hold(20, 45)),
    library_exercise("side_plank", "Side plank", "core", "I", "Bodyweight", "added", 5,
        ["Elbow under your shoulder, legs straight, feet stacked or staggered.",
         "Lift your hips until your body is straight. Hold, then switch sides."],
        "Hips dropping or rolling backward.", uni=True, presc=hold(15, 30)),
    library_exercise("face_pull", "Cable rope face pull", "shoulders", "G", "Cable", "total", 5,
        ["Set the rope at about face height or higher and step back.",
         "Pull toward your face with elbows high, separating your hands.",
         "Return slowly until your arms are straight."],
        "Leaning back and turning it into a row."),
    library_exercise("push_up", "Push-up", "chest", "G", "Bodyweight", "added", 5,
        ["Hands a little wider than your shoulders, body in one straight line.",
         "Lower your chest toward the floor with elbows about 45° from your body.",
         "Press back up without letting your hips sag."],
        "Hips dropping or elbows flaring straight out."),
    library_exercise("bulgarian_split_squat", "Dumbbell Bulgarian split squat", "legs", "A", "Dumbbell", "each", 5,
        ["Rest your back foot on a bench and step the front foot well forward.",
         "Lower your back knee toward the floor, keeping the front foot flat.",
         "Drive through the front foot. Do all reps, then switch legs."],
        "Standing too close to the bench, so the front heel lifts.", uni=True),
    library_exercise("kettlebell_swing", "Kettlebell swing", "legs", "B", "Kettlebell", "single", 5,
        ["Hinge and hike the bell back between your legs with a flat back.",
         "Snap your hips forward to float the bell to chest height.",
         "Let it fall, then hinge again. Your arms only guide it."],
        "Squatting the swing or lifting the bell with your arms.",
        presc=[dict(min=12, max=20, rir=2) for _ in range(3)]),
]
THREE_D = "dead_bug front_plank side_plank face_pull push_up bulgarian_split_squat kettlebell_swing".split()


# Local licensed footage and exercise photo pairs.
CLIPS = {
    'lateral_raise': 'https://wger.de/media/exercise-video/348/de69928a-8a35-4096-821c-1f46de5e0e03.MOV',
    'hack_squat': 'https://wger.de/media/exercise-video/375/effa7a81-dbdd-4014-83ee-ddf0fd835301.MOV',
    'leg_press': 'https://wger.de/media/exercise-video/371/6aae16b4-01b9-4eb4-935c-3250f84d2c59.MOV',
    'dumbbell_bench_press': 'https://wger.de/media/exercise-video/75/080c799b-8afd-4130-8d72-9cef0cd79f54.MOV',

    "incline_dumbbell_press": "https://wger.de/media/exercise-video/537/b9c937e9-daeb-42a9-be8e-7a77e368478c.MOV",
    "machine_shoulder_press": "https://wger.de/media/exercise-video/543/dbfd396b-1aab-4a64-a50b-2c31ff0a2cf7.MOV",
    "dumbbell_overhead_extension": "https://wger.de/media/exercise-video/211/85f6eb25-a76c-409e-9af9-497794ac0dfb.MOV",
    "dumbbell_skull_crusher": "https://wger.de/media/exercise-video/245/c253303e-9160-4f1f-b4fe-daf1e6c8661d.MOV",
    "overhead_rope_extension": "https://wger.de/media/exercise-video/659/1f2eb3b6-3185-429f-8330-26dc88f39aff.MOV",
    "hamstring_curl": "https://wger.de/media/exercise-video/366/43df4b79-d4c3-4fbf-bcb5-e0d825b84120.MOV",
    "dumbbell_curl": "https://wger.de/media/exercise-video/92/8bfb917c-3d0d-49b9-8073-5d7e01c1b894.MOV",
    "hammer_curl": "https://wger.de/media/exercise-video/272/df069052-2173-4f24-855f-a0eebe729f24.MOV",
}
PERSONAL_CLIPS = {
    "leg_extension": ("https://www.tiktok.com/@1bigten.fit/video/7711506940282555678", "Alex Fumbah"),
    "hamstring_curl": ("https://www.tiktok.com/@1bigten.fit/video/7711506940282555678", "Alex Fumbah"),
    "standing_barbell_shoulder_press": ("https://www.tiktok.com/@1bigten.fit/video/7700274050924416286", "Alex Fumbah"),
    "machine_chest_press": ("https://www.tiktok.com/@1bigten.fit/video/7692922078218947871", "Alex Fumbah"),
    "romanian_deadlift": ("https://www.tiktok.com/@1bigten.fit/video/7711506940282555678", "Alex Fumbah"),
    "barbell_bench_press": ("https://www.tiktok.com/@1bigten.fit/video/7692958930409983262", "Alex Fumbah"),
    "chest_supported_machine_row": ("https://www.tiktok.com/@1bigten.fit/video/7710308813273894175", "Alex Fumbah"),
    "single_arm_dumbbell_curl": ("https://www.tiktok.com/@1bigten.fit/video/7691839780115500318", "Alex Fumbah"),
    "lat_pulldown": ("https://www.tiktok.com/@1bigten.fit/video/7693594021377166622", "Alex Fumbah"),
    "machine_dip": ("https://www.tiktok.com/@1bigten.fit/video/7701382178122255647", "Alex Fumbah"),
    "pendulum_squat": ("https://www.tiktok.com/@1bigten.fit/video/7709181162698149151", "Alex Fumbah"),
    "machine_shoulder_press": ("https://www.tiktok.com/@1bigten.fit/video/7701382178122255647", "Alex Fumbah"),
    "pec_deck_fly": ("https://www.tiktok.com/@1bigten.fit/video/7701382178122255647", "Alex Fumbah"),
    "single_arm_cable_pushdown": ("https://www.tiktok.com/@1bigten.fit/video/7708890471463931166", "Alex Fumbah"),
}
CC_CLIPS = {
    "dumbbell_fly": ("https://www.youtube.com/watch?v=T-Ecfg7smog", "Fitnessyard"),
    "machine_dip": ("https://www.youtube.com/watch?v=iZ9Oq8-cU4A", "David Kimmerle"),
    "chest_supported_dumbbell_row": ("https://www.youtube.com/watch?v=llFTFDwmGcw", "Colossus Fitness"),
    "machine_chest_press": ("https://www.youtube.com/watch?v=oM7lwgPFXf8", "Avid Fitness"),
    "back_extension": ("https://www.youtube.com/watch?v=1ZHDQK4UxXI", "Fitnessyard"),
    "lat_pulldown": ("https://www.youtube.com/watch?v=ZxgD_89klTQ", "Colossus Fitness"),
    "barbell_bench_press": ("https://www.youtube.com/watch?v=nU35lVLojjM", "Avid Fitness"),
    "dumbbell_overhead_press": ('https://commons.wikimedia.org/wiki/File:How_To_Properly_Dumbbell_Shoulder_Press.webm', 'Colossus Fitness'),
    "close_grip_pulldown": ('https://www.youtube.com/watch?v=Gspnzli9v2Y', 'Colossus Fitness'),
    'split_squat': ('https://www.youtube.com/watch?v=YAl7_P5X-Pg', 'John Coleman'),
    'goblet_squat': ('https://www.youtube.com/watch?v=IkzC-EFch3g', 'David Kimmerle'),
    'romanian_deadlift': ('https://www.youtube.com/watch?v=4gvDmkwkfis', 'Lance Goyke'),
    'hip_thrust': ('https://www.youtube.com/watch?v=qiKrci3j2Sw', 'Strength and Performance Stockport'),
    'arnold_press': ('https://www.youtube.com/watch?v=OiolbUqJUnc', 'Lance Goyke'),
    'one_arm_dumbbell_row': ('https://www.youtube.com/watch?v=9VOqrs1XDEQ', 'Fitnessyard'),
    'seated_cable_row': ('https://www.youtube.com/watch?v=rBxR5ewesFk', 'Paul Sandburg Fitness'),
    'incline_dumbbell_curl': ('https://www.youtube.com/watch?v=EGO5tEUq1Kc', 'Avid Fitness'),
    'rope_pushdown': ('https://www.youtube.com/watch?v=F9WsyO8mk_k', 'Lance Goyke'),
    'dumbbell_floor_press': ('https://www.youtube.com/watch?v=HaCcFcWwlI4', 'Lance Goyke'),
    'kettlebell_floor_press': ('https://www.youtube.com/watch?v=nROrDDlXg30', 'Cavemantraining'),
    'dumbbell_reverse_lunge': ('https://www.youtube.com/watch?v=Xd0jXnqLDEQ', 'Avid Fitness'),
    'dumbbell_calf_raise': ('https://www.youtube.com/watch?v=oufRL_SB6Mk', 'David Kimmerle'),
    'kettlebell_goblet_squat': ('https://www.youtube.com/watch?v=yi8acorycAw', 'Strive4impact'),
    'dumbbell_concentration_curl': ('https://www.youtube.com/watch?v=-9N7N67GzFQ', 'Fitnessyard'),
    'close_grip_pulldown': ('https://www.youtube.com/watch?v=Gspnzli9v2Y', 'Colossus Fitness'),

    "dumbbell_reverse_fly": ("https://www.youtube.com/watch?v=0WGfrGFsr-k", "Fitnessyard"),
    "kettlebell_curl": ("https://www.youtube.com/watch?v=MMXjeLrdHks", "KettleWarrior"),
    "kettlebell_overhead_extension": ("https://www.youtube.com/watch?v=OLG2S5d1fu8", "Eaton PT"),
    "kettlebell_deadlift": ("https://www.youtube.com/watch?v=B7q35TKact0", "Lance Goyke"),
    "kettlebell_row": ("https://www.youtube.com/watch?v=SyNxj7epvPE", "Men’sPower"),
    "kettlebell_overhead_press": ("https://www.youtube.com/watch?v=nnuHtXD2z6w", "Strive4impact"),
}
PHOTO_DEMOS = set("barbell_bench_press chest_supported_dumbbell_row dumbbell_calf_raise dumbbell_concentration_curl dumbbell_floor_press dumbbell_fly dumbbell_reverse_lunge kettlebell_floor_press kettlebell_goblet_squat".split())
for exercise in EX:
    if exercise["id"] in THREE_D:
        exercise.update(clip=True, clip_3d=True, clip_author="TalktoFit", clip_license="MIT",
                        clip_source="https://github.com/cihataykas/talktofit-3d-exercises",
                        clip_license_url="https://github.com/cihataykas/talktofit-3d-exercises/blob/main/LICENSE")
        continue
    exercise["clip"] = exercise["id"] in CLIPS or exercise["id"] in CC_CLIPS or exercise["id"] in PERSONAL_CLIPS
    if exercise["clip"]:
        if exercise["id"] in PERSONAL_CLIPS:
            exercise["clip_source"], exercise["clip_author"] = PERSONAL_CLIPS[exercise["id"]]
            exercise["clip_license"] = "Rights not specified"
            exercise["clip_license_url"] = exercise["clip_source"]
        elif exercise["id"] in CC_CLIPS:
            exercise["clip_source"], exercise["clip_author"] = CC_CLIPS[exercise["id"]]
            exercise["clip_license"] = "CC BY 3.0"
            exercise["clip_license_url"] = "https://creativecommons.org/licenses/by/3.0/"
        else:
            exercise["clip_source"] = CLIPS[exercise["id"]]
    if exercise["id"] in PHOTO_DEMOS:
        exercise["frames"] = 2

GEAR = {
    "Machine": "leg_press hack_squat back_extension machine_shoulder_press machine_chest_press machine_dip hamstring_curl",
    "Cable": "lat_pulldown seated_cable_row close_grip_pulldown rope_pushdown overhead_rope_extension",
    "Barbell": "hip_thrust",
    "Dumbbell": ("split_squat goblet_squat romanian_deadlift dumbbell_overhead_press arnold_press dumbbell_bench_press "
                 "incline_dumbbell_press one_arm_dumbbell_row dumbbell_curl hammer_curl incline_dumbbell_curl "
                 "dumbbell_overhead_extension lateral_raise"),
}
legacy_gear = {id: gear for gear, ids in GEAR.items() for id in ids.split()}
for exercise in EX:
    if exercise["id"] in legacy_gear:
        exercise["gear"] = legacy_gear[exercise["id"]]

# Equipment each exercise needs. A gym lists what it has; anything it can't support is replaced
# by the first workable entry in SWAPS. To add a gym, add one entry to GYMS.
NEEDS = {
    "dumbbells": "split_squat goblet_squat romanian_deadlift dumbbell_curl hammer_curl dumbbell_overhead_extension lateral_raise single_arm_dumbbell_curl dumbbell_floor_press dumbbell_reverse_lunge dumbbell_calf_raise dumbbell_reverse_fly",
    "dumbbells bench": "dumbbell_overhead_press arnold_press dumbbell_bench_press incline_dumbbell_press one_arm_dumbbell_row incline_dumbbell_curl dumbbell_fly chest_supported_dumbbell_row dumbbell_concentration_curl dumbbell_skull_crusher bulgarian_split_squat",
    "kettlebells": "kettlebell_floor_press kettlebell_goblet_squat kettlebell_deadlift kettlebell_overhead_press kettlebell_curl kettlebell_overhead_extension kettlebell_swing",
    "kettlebells bench": "kettlebell_row",
    "mat": "dead_bug front_plank side_plank push_up",
    "press_machine": "machine_shoulder_press machine_chest_press",
    "high_pulley": "lat_pulldown close_grip_pulldown single_arm_cable_pushdown",
    "high_pulley rope": "rope_pushdown overhead_rope_extension face_pull",
    "low_row": "seated_cable_row",
    "leg_extension": "leg_extension",
    "leg_curl": "hamstring_curl",
    "barbell": "standing_barbell_shoulder_press",
    "barbell bench": "hip_thrust",
    "barbell bench rack": "barbell_bench_press",
    "leg_press": "leg_press",
    "hack_squat": "hack_squat",
    "pendulum_squat": "pendulum_squat",
    "back_extension": "back_extension",
    "dip_machine": "machine_dip",
    "row_machine": "chest_supported_machine_row",
    "pec_deck": "pec_deck_fly",
}
needs = {id: tags.split() for tags, ids in NEEDS.items() for id in ids.split()}
for exercise in EX:
    exercise["needs"] = needs[exercise["id"]]

SWAPS = {id: alternatives.split() for id, alternatives in {
    "pendulum_squat": "goblet_squat split_squat dumbbell_reverse_lunge kettlebell_goblet_squat",
    "hack_squat": "goblet_squat split_squat",
    "leg_press": "goblet_squat split_squat",
    "romanian_deadlift": "kettlebell_deadlift",
    "hip_thrust": "romanian_deadlift kettlebell_deadlift",
    "back_extension": "romanian_deadlift kettlebell_deadlift",
    "machine_shoulder_press": "dumbbell_overhead_press arnold_press kettlebell_overhead_press",
    "standing_barbell_shoulder_press": "dumbbell_overhead_press arnold_press kettlebell_overhead_press",
    "machine_chest_press": "dumbbell_bench_press incline_dumbbell_press dumbbell_floor_press",
    "barbell_bench_press": "dumbbell_bench_press incline_dumbbell_press dumbbell_floor_press",
    "pec_deck_fly": "dumbbell_fly incline_dumbbell_press",
    "lat_pulldown": "close_grip_pulldown one_arm_dumbbell_row",
    "close_grip_pulldown": "lat_pulldown one_arm_dumbbell_row",
    "seated_cable_row": "chest_supported_dumbbell_row one_arm_dumbbell_row",
    "chest_supported_machine_row": "seated_cable_row chest_supported_dumbbell_row one_arm_dumbbell_row",
    "machine_dip": "dumbbell_overhead_extension dumbbell_skull_crusher kettlebell_overhead_extension",
    "single_arm_cable_pushdown": "dumbbell_overhead_extension dumbbell_skull_crusher",
    "rope_pushdown": "single_arm_cable_pushdown dumbbell_overhead_extension",
    "overhead_rope_extension": "dumbbell_overhead_extension dumbbell_skull_crusher",
    "leg_extension": "dumbbell_reverse_lunge split_squat",
    "hamstring_curl": "kettlebell_deadlift dumbbell_calf_raise",
    "face_pull": "dumbbell_reverse_fly",
}.items()}

# A gym without an "equipment" list has everything, so it gets the trainer's original lineup.
GYMS = {
    "home": {"label": "Home gym", "summary": "Matrix multi-station, adjustable bench, dumbbells up to 50 lb, kettlebells.",
             "dumbbell_max": 50,
             "equipment": "dumbbells kettlebells bench mat press_machine high_pulley low_row leg_extension leg_curl".split()},
    "full": {"label": "Full gym", "summary": "Every machine and barbell. The trainer's original lineup."},
}

def focus(label, summary, minutes, **blocks):
    return dict(label=label, summary=summary, minutes=minutes,
                blocks=[dict(slot=slot, ex=exercises.split()) for slot, exercises in blocks.items()])

FOCUSES = {
    "full": {"label": "Full body", "summary": "Train legs, upper body, and arms across a three-week schedule.", "minutes": 55},
    "legs": focus("Legs", "Start with a squat and hinge, then finish with leg extensions and hamstring curls.", 40,
                  A="pendulum_squat", B="romanian_deadlift", G="leg_extension", H="hamstring_curl"),
    "arms": focus("Arms", "Alternate a biceps move and a triceps move in each superset. Rest after both.", 30,
                  F="single_arm_dumbbell_curl single_arm_cable_pushdown", G="machine_dip"),
    "chest": focus("Chest", "Start with a barbell press, then use the chest press and pec deck.", 35,
                   D="barbell_bench_press", G="machine_chest_press", H="pec_deck_fly"),
    "back": focus("Back", "Use a pulldown and a chest-supported row.", 30,
                  E="lat_pulldown", G="chest_supported_machine_row"),
    "shoulders": focus("Shoulders", "Press with the machine and barbell.", 25,
                       C="machine_shoulder_press", G="standing_barbell_shoulder_press"),
    "core": focus("Core", "A short circuit: dead bug, front plank and side plank.", 12,
                  I="dead_bug front_plank side_plank"),
}

# Trainer-led options for future workouts; existing sessions keep their original IDs.
POOLS = {
  "A": ["pendulum_squat"],
  "B": ["romanian_deadlift"],
  "C": ["machine_shoulder_press", "standing_barbell_shoulder_press"],
  "D": ["barbell_bench_press", "machine_chest_press"],
  "E": ["lat_pulldown", "chest_supported_machine_row"],
  "Fb": ["single_arm_dumbbell_curl"],
  "Ft": ["single_arm_cable_pushdown", "machine_dip"],
}
ROT = [tuple((s + i) % len(POOLS[k]) for i, k in enumerate(["A", "B", "C", "D", "E", "Fb", "Ft"])) for s in range(9)]
FINISHER = {1: "hamstring_curl", 2: "leg_extension"}

rotation = []
for s, t in enumerate(ROT):
    week, day = s // 3, s % 3
    keys = ["A", "B", "C", "D", "E", "Fb", "Ft"]
    pick = {k: POOLS[k][t[i]] for i, k in enumerate(keys)}
    blocks = [{"slot": k, "ex": [pick[k]]} for k in "ABCDE"]
    blocks.append({"slot": "F", "ex": [pick["Fb"], pick["Ft"]]})
    if day in FINISHER:
        blocks.append({"slot": "X", "ex": [FINISHER[day]]})
    rotation.append({"id": f"W{week+1}D{day+1}", "week": week + 1, "day": day + 1, "blocks": blocks})

S = lambda lo, hi, rir, n: [{"min": lo, "max": hi, "rir": rir} for _ in range(n)]
RPT = lambda rir: [{"min": 4, "max": 6, "rir": rir}, {"min": 8, "max": 10, "rir": rir}, {"min": 10, "max": 12, "rir": rir}]

plan = {
  "version": 2,
  "title": "Drop50 — Lean in 90",
  "source": "trainer.neal full-body 3x/week framework",
  "slots": {
    "A": {"label": "Squat", "kind": "compound", "rest": 150},
    "B": {"label": "Hinge", "kind": "compound", "rest": 150},
    "C": {"label": "Vertical push", "kind": "compound", "rest": 120},
    "D": {"label": "Horizontal push", "kind": "compound", "rest": 120},
    "E": {"label": "Pull", "kind": "compound", "rest": 120},
    "F": {"label": "Arms", "kind": "arms", "rest": 75},
    "G": {"label": "Accessory", "kind": "arms", "rest": 75},
    "H": {"label": "Accessory", "kind": "arms", "rest": 75},
    "I": {"label": "Core", "kind": "arms", "rest": 60},
    "X": {"label": "Finisher", "kind": "finisher", "rest": 60},
  },
  "phases": [
    {"month": 1, "name": "Quality & Form", "scheme": "straight", "rir_label": "2–3 in the tank",
     "summary": "Moderate reps, perfect technique, never to failure. Let your body learn the movements.",
     "rules": ["Focus on good technique and controlling the weight.", "Moderate rep ranges (8–12).", "Don't train to failure.", "Build a strong foundation."],
     "presc": {"compound": S(8, 12, 2.5, 3), "arms": S(10, 12, 2.5, 3), "finisher": S(12, 15, 2.5, 2)}},
    {"month": 2, "name": "Reverse Pyramid", "scheme": "rpt", "rir_label": "1–2 in the tank",
     "summary": "Heaviest set first, then drop the weight and add reps. Still not to failure.",
     "rules": ["Set 1: heavy, 4–6 reps.", "Set 2: lighter, 8–10 reps.", "Set 3: lighter, 10–12 reps.", "Leave 1–2 reps in reserve on all sets."],
     "presc": {"compound": RPT(1.5), "arms": S(10, 12, 1.5, 3), "finisher": S(12, 15, 1.5, 2)}},
    {"month": 3, "name": "Increase Intensity", "scheme": "rpt", "rir_label": "to failure",
     "summary": "Same reverse pyramid, every set taken to failure. This is where strength and physique jump.",
     "rules": ["Same reverse pyramid.", "Go to failure on each set.", "Squats and hinges: stop at the last clean rep.", "Use a spotter or machines when pushing presses to failure."],
     "presc": {"compound": RPT(0), "arms": S(10, 12, 0, 3), "finisher": S(12, 15, 0, 2)}},
  ],
  "exercises": EX,
  "groups": GROUPS,
  "focuses": FOCUSES,
  "gyms": GYMS,
  "swaps": SWAPS,
  "pools": {"A": POOLS["A"] + ["goblet_squat"], "B": POOLS["B"], "C": POOLS["C"], "D": POOLS["D"],
            "E": POOLS["E"] + ["close_grip_pulldown"], "Fb": POOLS["Fb"], "Ft": POOLS["Ft"] + ["dumbbell_overhead_extension"], "X": ["lateral_raise", "hamstring_curl"]},
  "rotation": rotation,
  "one_rule": "Track your weights and reps and try to beat them every week.",
  "diet": {
    "headline": "If you're not in a calorie deficit, you can forget about losing fat and getting lean.",
    "deficit": [500, 700],
    "macros_g_per_kg": {"protein": [1.8, 2.2], "carbs": [2, 4], "fat": [0.6, 1.0]},
    "macro_basis": "goal",
    "foods": ["Lean meats (chicken, turkey, lean beef)", "Fish (salmon, tuna, white fish)", "Eggs", "Rice, potatoes, oats, pasta",
              "Vegetables (broccoli, spinach, peppers)", "Fruit (banana, berries, apple)", "Greek yogurt", "Cottage cheese",
              "Wholegrain bread", "Healthy fats (olive oil, nuts, avocado)", "Protein powder", "Low-calorie foods (salad, soups)"],
    "meal_plans": [
      {"name": "Option 1", "kcal": 2000, "meals": ["Oats, protein powder, banana", "Chicken, rice, vegetables", "Greek yogurt, berries", "Lean beef, potatoes, vegetables"]},
      {"name": "Option 2", "kcal": 2500, "meals": ["Eggs, wholegrain toast, fruit", "Turkey, pasta, vegetables", "Protein shake, banana, nuts", "Salmon, rice, vegetables"]},
      {"name": "Option 3", "kcal": 2500, "meals": ["Greek yogurt, oats, berries", "Chicken wrap (wholegrain), salad", "Cottage cheese, fruit, nuts", "Lean beef, potatoes, vegetables"]},
    ],
    "motto": "Simple and boring = faster results.",
  },
  "steps": {"goal": 10000, "split": [["Early morning", 3000], ["Mid afternoon", 4000], ["Late evening", 3000]]},
  "media_credit": "Video and photo credits appear with each demonstration.",
}
json.dump(plan, open(OUT, "w"), indent=1, ensure_ascii=False)
print("wrote", OUT, len(rotation), "sessions", len(EX), "exercises")
for r in rotation:
    print(r["id"], " | ".join("+".join(b["ex"]) for b in r["blocks"]))
