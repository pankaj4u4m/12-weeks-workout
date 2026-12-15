"""Generate a private, conservative mobility and strength program."""
import json, math, statistics
from pathlib import Path
root = Path(__file__).resolve().parents[1]
programs = root / "programs"
media = {}
for file in sorted(programs.glob("program-[123].json")):
    for w in json.loads(file.read_text())["weeks"]:
        for workout in w["workouts"]:
            for section in workout["sections"]:
                for ex in section["exercises"]:
                    media.setdefault(ex["name"], {}).update({k:v for k,v in ex.items() if k in ("wgerId","exerciseDbId","freeExerciseDbId","bundledMediaAsset","externalMediaUrl") and v})
demo_pages = {'Calf Stretch': 'https://www.southtees.nhs.uk/resources/upper-calf-stretch/', 'Bent-Knee Calf Stretch': 'https://www.southtees.nhs.uk/resources/lower-calf-stretch/', 'Hamstring Stretch': 'https://www.southtees.nhs.uk/resources/hamstring-stretch-1/', 'Thoracic Open Book': 'https://www.rehabhero.ca/exercise/thoracic-open-book', 'Wall Slide': 'https://www.rehabhero.ca/exercise/serratus-wall-slide', 'Ankle Rock': 'https://www.rehabhero.ca/exercise/ankle-rocks', 'Clamshell': 'https://www.rehabhero.ca/exercise/clamshells', 'Doorway Chest Stretch': 'https://www.rehabhero.ca/exercise/doorway-chest-stretch', 'Dead Bug': 'https://www.rehabhero.ca/exercise/dead-bug', 'Romanian Deadlift': 'https://www.muscleandstrength.com/exercises/romanian-deadlift', 'Calf Raises': 'https://www.nhs.uk/live-well/exercise/strength-and-flex-exercise-plan-how-to-videos/'}
demo_pages.update({'Easy March': 'https://www.nhs.uk/live-well/exercise/how-to-warm-up-before-exercising/', 'Dumbbell Goblet Squat': 'https://www.muscleandstrength.com/exercises/dumbbell-goblet-squat', 'Rear Delt Fly': 'https://www.muscleandstrength.com/exercises/bent-over-dumbbell-reverse-fly.html', 'Glute Bridge': 'https://www.muscleandstrength.com/exercises/bodyweight-glute-bridge', 'Dumbbell Shoulder Press': 'https://www.muscleandstrength.com/exercises/standing-dumbbell-press.html', 'Dumbbell Row': 'https://www.muscleandstrength.com/exercises/bent-over-dumbbell-row.html'})
def ex(name, seconds, note):
    out = {"raw":f"{seconds}s {name} · {note}", "name":name,"seconds":seconds,**media.get(name,{})}
    key = name.removesuffix(" L").removesuffix(" R")
    if key in demo_pages:
        out["demoPageUrl"] = demo_pages[key]
    return out
def section(title, exercises, rest=60):
    return {"title":title,"exercises":exercises,"restAfterSeconds":rest}
def pair(name,t,note):
    return [ex(name+" L",t,note),ex(name+" R",t,note)]
def make_week(w):
    phase=(w-1)//3
    t=(45,50,55,60)[phase]
    reps=(8,10,10,12)[phase]
    warm=[ex("Easy March",45,"gentle; no bouncing"),ex("Standing Hip Circles",25,"small controlled circles"),ex("Arm Circle Forward",25,"comfortable range")]
    stretches=pair("Calf Stretch",30,"straight rear knee; heel down; gentle")+pair("Bent-Knee Calf Stretch",30,"rear heel down; gently bend rear knee")+pair("Hamstring Stretch",30,"gentle stretch; soft knee; stop if nerve symptoms")
    books=pair("Thoracic Open Book",30,"gentle rotation; knees supported")
    squat=ex("Dumbbell Goblet Squat",t,f"Up to {reps} reps; bodyweight and shallow range until comfortable; stop if symptoms rise")
    rdl=ex("Romanian Deadlift",t,f"{reps} light reps; hip hinge, soft knees")
    calves=ex("Calf Raises",t,f"{reps} double-leg raises on floor; 3 seconds lowering")
    days=[
       [ex("Wall Sit",20+5*phase,"shallow bend only; stop if symptoms rise"),ex("Push-ups",t,"6–12 easy reps; rest remaining time"),ex("Dumbbell Row",t,f"{reps} reps; neutral back"),rdl,calves],
       pair("Thoracic Open Book",35,"side lying; rotate gently")+[ex("Wall Slide",40,"slow comfortable range")]+pair("Ankle Rock",30,"heel down; comfortable range"),
       [squat,ex("Glute Bridge",t,f"{reps} reps; squeeze glutes"),ex("Dumbbell Shoulder Press",t,f"{reps} easy reps")]+pair("Clamshell",35,"8–12 slow reps; hips stacked"),
       pair("Thoracic Open Book",35,"side lying; rotate gently")+[ex("Wall Slide",40,"slow comfortable range")]+pair("Ankle Rock",30,"heel down; comfortable range"),
       [squat,rdl,ex("Rear Delt Fly",t,f"{reps} light reps"),calves,ex("Dead Bug",t,"alternate slowly; keep back comfortable")],
       books+[ex("Wall Slide",30,"easy range"),ex("Doorway Chest Stretch",30,"gentle opening")],
       books+[ex("Wall Slide",30,"easy range"),ex("Doorway Chest Stretch",30,"gentle opening")]
    ]
    workouts=[]
    for i,day in enumerate(days,1):
        if i==7:
            sections=[section("Optional recovery · rest if needed",stretches+books,0)]
        else:
            sections=[section("Warm-up",warm),section("Rep 1",day),section("Rep 2",day),section("Stretching",stretches+(books if i in (1,3,5) else []),0)]
        seconds=sum(s["restAfterSeconds"]+sum(e["seconds"] for e in s["exercises"]) for s in sections)
        workouts.append({"index":i,"sections":sections,"estimatedMinutes":math.ceil(seconds/60)})
    return {"number":w,"workouts":workouts}
p={"id":"program-4","title":"Mobility & Full Body · Knee-Friendly","level":"INTERMEDIATE","focusAreas":["FULL_BODY","LEGS","STRENGTH","CORE","UPPER_BODY"],"equipment":["HOME"],"weeks":[make_week(w) for w in range(1,13)]}
p["sessionMinutes"]=int(statistics.median(x["estimatedMinutes"] for w in p["weeks"] for x in w["workouts"]))
entry={k:v for k,v in p.items() if k!="weeks"}|{"weeks":12,"file":"programs/program-4.json"}
for folder in (programs,root/"app/src/main/assets/programs",root/"app/src/wasmJsMain/resources/programs"):
    (folder/"program-4.json").write_text(json.dumps(p,ensure_ascii=False,indent=2)+"\n")
    index=json.loads((folder/"index.json").read_text())
    index["programs"]=[x for x in index["programs"] if x["id"]!=p["id"]]+[entry]
    (folder/"index.json").write_text(json.dumps(index,ensure_ascii=False,indent=2)+"\n")
assert len(p["weeks"])==12 and all(len(w["workouts"])==7 for w in p["weeks"])
print("84 sessions, 36 strength sessions, median",p["sessionMinutes"],"min")
