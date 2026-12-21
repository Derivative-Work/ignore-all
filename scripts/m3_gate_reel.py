"""One reel of everything the M3 gate asks the human to judge (plan questions 19 to 30), in question order.

Each part opens with a card: the question, what it shows, the words to check and what is already noted. Then the
review clips with the edit's sound (Codex's previews, scaled up), then the 1080p GPU stills, each labelled. Every
part is a chapter. Usage (the project's Python, from the repository's root):

    .venv/bin/python -I scripts/m3_gate_reel.py [out.mp4]

Writes its pieces to scratch/m3reel/ and the reel to review/m3/m3_gate_reel.mp4, with an index of the chapters
beside it (.txt). Reads only review/m3/*.mp4, assets/gen/blender/m3/*_1080/ and timing/map.json; runs ffmpeg."""
import json
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "scratch/m3reel"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "review/m3/m3_gate_reel.mp4"
M3 = ROOT / "assets/gen/blender/m3"
REV = ROOT / "review/m3"
W, H, BAR = 1920, 1080, 60
PW, PH = 1812, 1020  # the picture under the bar, 16:9
BG, CREAM, GOLD, DIM = "#120a0c", "#fbf3df", "#c8963c", "#9c8f80"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
STILL, LONG = 2.0, 6.0
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-r", "24",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

MAP = json.load(open(ROOT / "timing/map.json"))
SHOTS = {s["id"]: s for s in MAP["shots"]}
WORDS = [(w["frame"], w["w"]) for line in MAP["lines"] for w in line["words"]]


def sung(shot, f):
    """The word that starts on this frame of the shot, or within two frames before it."""
    start = SHOTS[shot]["start_frame"]
    hits = [w for frame, w in WORDS if 0 <= start + f - 1 - frame <= 2]
    return hits[-1].strip(".,!?;:\"'") if hits else ""


def framed(name, label=None):
    """A still named <shot>_<frame>, labelled with its shot, frame and the word sung there."""
    shot, _, f = name.rpartition("_")
    word = sung(shot, int(f))
    text = f"{shot} / {int(f)}" + (f", '{word}'" if word else "")
    return name, (f"{text}: {label}" if label else text)


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else SANS, size)


def wrap(draw, text, f, width):
    """Lines of text that fit the width at this font."""
    words, lines, line = text.split(), [], ""
    for word in words:
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=f) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line] if line else lines


S = []  # the parts, in the order of the plan's questions


def part(n, plan, title, source, question, shows, noted=(), words=None, clips=(), stills=()):
    S.append(dict(n=n, plan=plan, title=title, source=source, question=question, shows=shows, noted=list(noted),
                  words=words, clips=list(clips), stills=list(stills)))


def from_folder(folder, items, secs=STILL):
    """(path, label, seconds) for each name=label, or (name, label, seconds)."""
    out = []
    for item in items:
        if isinstance(item, tuple):
            name, label, *rest = item
            s = rest[0] if rest else secs
        else:
            name, _, label = item.partition("=")
            s = secs
        out.append((M3 / folder / f"{name}.png", label, s))
    return out


part(1, 19, "The street", "Production log 21 to 23",
     "Do you approve the street?",
     "Shots 2 and 26 with the song (new 960x540 previews of the finished street), then 16 stills at 1080p. "
     "Shot 41 plays again with the probe's shots.",
     ["In 41 the window's bars cross the E of THE and the O of TOWN; both still read.",
      "In 41 the probe's far arm leaves the frame at the left.",
      "The club's window is dark from outside."],
     clips=[(REV / "street_2.mp4", "Shot 2, with the song (960x540 preview)"),
            (REV / "street_26.mp4", "Shot 26, with the song (960x540 preview)")],
     stills=from_folder("street_1080", [
         "2_001=Shot 2, before the neon", "2_079=Shot 2, its last frame", "26_054=Shot 26, the edge bulbs",
         "26_090=Shot 26, fully lit", "41_001=Shot 41, the probe and the rival's sign", "s_board=The club's sign",
         "s_neon=Neon", "s_canopy=Canopy", "s_doors=The club's doors", "s_road=Kerb, drain and wet road",
         "s_upper=Upper storeys", "s_rival=The rival, lit", "s_rival_dark=The rival, dark", "s_shops=Shops",
         "s_window=The club's window from outside", "wide=The club, with the street outside"]))

part(2, 20, "The posters", "Production log 21 to 23",
     "Are the posters right for the two acts?",
     "The club's posters and the rival's, at 1080p, held six seconds each.",
     stills=from_folder("street_1080", ["s_poster=The club's posters", "s_rival_posters=The rival's posters"], LONG))

part(3, 21, "The marionette", "Production log 27; human interventions 11",
     "Is the poem right, and do the marionette's ears and the tangerine's segments pass?",
     "Shots 8 to 12 and 52 with the song (8, 9 and 9a new; 10 to 12 as in round 2), the poem as it is written in 9a, "
     "the finished card, then the ear and the segments, at 1080p.",
     ["9a's camera stops at the bowl, then rushes in over the last line; the hand leaves the frame in the last "
      "four frames.",
      "The poem's reflection in the inkwell's glass shows mirrored fragments, one like 'Dies'.",
      "Close up, the juice sacs make a regular pattern, and the pith threads look like cracks."],
     clips=[(REV / "verse1_8to12.mp4", "Shots 8 to 12, with the song (640x360 preview)"),
            (REV / "verse1_52.mp4", "Shot 52, with the song (640x360 preview)")],
     stills=from_folder("verse1_1080", [
         ("9a_058", "9a / 58, the title by 'then'", 3), ("9a_100", "9a / 100, 'if you please'", 3),
         ("9a_150", "9a / 150, the second dip", 3), ("9a_188", "9a / 188, three lines", 3),
         ("9a_213", "9a / 213, back from the bowl", 3), ("9a_227", "9a / 227, 'tangerines'", 3),
         ("9a_250", "9a / 250, the full stop", 3), ("9a_256", "9a / 256, the pen lifts", 3),
         ("p_card", "The card at the end of 9a", 10), ("p_ear", "The ear, recarved", 5),
         ("p_segments", "The segments, reshaded", 5), ("p_tangerines", "The tangerines", 4)]))

part(4, 22, "Backstage", "Production log 26 and 28",
     "Does backstage pass, apart from the mirror's edge, the towel, the coat and the lipstick?",
     "Shots 16 to 20 and 34 with the song (18 holds its last frame), then 31 stills at 1080p.",
     ["The mirror's lost silvering is ink-black and jagged, like a scorched edge; 16 holds on it for about "
      "three seconds.",
      "The towel hangs like a thin lace curtain; from above, the coat on the chair is a grey shell.",
      "Close up, the lipstick's skips and build-up are faint.",
      "Close up, the upper brick is still clean and the paint loss stippled; the clutter is laid out evenly."],
     clips=[(REV / "backstage_16to20.mp4", "Shots 16 to 20, with the song (640x360 preview)"),
            (REV / "backstage_34.mp4", "Shot 34, with the song (640x360 preview)")],
     stills=from_folder("backstage_1080", [
         "16_001=16 / 1", "16_197=16 / 197 (rests)", "16_274=16 / 274", "17_001=17 / 1",
         "17_095=17 / 95 (the plate reads)", "17_118=17 / 118", "18_001=18 / 1", "18_020=18 / 20 (open)",
         "18_048=18 / 48 (the opening fills)", "19_001=19 / 1", "19_056=19 / 56 (crosses)", "19_102=19 / 102",
         "20_001=20 / 1", "20_078=20 / 78 (blind up)", "20_110=20 / 110 (ring settles)", "20_178=20 / 178",
         "34_001=34 / 1", "34_201=34 / 201", "34_231=34 / 231",
         "b_brick=Brick at a cage lamp", "b_door=The door, kick plate and ramp", "b_plate=The plate",
         "b_corridor=The corridor", "b_rack=The costume rack", "b_table=The dressing table",
         "b_vanity=The dressing room", "b_mirror=The mirror", "b_lipstick=The lipstick", "b_blind=The blind",
         "b_view=Across the airshaft", "b_neighbour=The neighbour's room"]))

part(5, 23, "The rivals", "Production log 29 and 30",
     "Do the rivals pass, apart from the rabbit's nose?",
     "Shots 27 to 28 and 30 to 31 with the song, then 29 stills at 1080p.",
     ["Close up, the rabbit's nose is a smooth pink bulb, more a rat's than a rabbit's, and the head has "
      "narrowed towards a rodent's.",
      "The panel's wear is in dark smudges, a little like soot; the cloth's fringe is out of frame in 31."],
     clips=[(REV / "rivals_27to28.mp4", "Shots 27 and 28, with the song (640x360 preview)"),
            (REV / "rivals_30to31.mp4", "Shots 30 and 31, with the song (640x360 preview)")],
     stills=from_folder("rivals_1080", [
         "27_001=27 / 1", "27_038=27 / 38 (mid-tilt)", "27_048=27 / 48 (clicks)", "27_064=27 / 64",
         "27_093=27 / 93", "28_001=28 / 1", "28_042=28 / 42 (a new line of notes)", "28_074=28 / 74 (underlined)",
         "28_090=28 / 90", "30_001=30 / 1", "30_061=30 / 61 (grand)", "30_087=30 / 87 (upon my head)",
         "30_098=30 / 98", "31_001=31 / 1", "31_010=31 / 10 (twitch)", "31_030=31 / 30 (twitch)",
         "31_039=31 / 39 (the ear turns)", "31_049=31 / 49",
         "r_camera=The studio camera", "r_hand=The mechanical hand", "r_panel=The switch panel",
         "r_recorder=The recorder, empty reels", "r_notepad=The stenographer's pad", "r_steps=The steps up the hill",
         "r_poster=The poster", "r_hat=The top hat", "r_rabbit=The rabbit", "r_ears=The ears, the spot behind them",
         "r_paws=The forepaws on the brim"]))

part(6, 24, "The hotel", "Production log 31; decisions 19",
     "Does the hotel pass, and are its words right: the venue names and the board's heading?",
     "Shots 13, 21 and 37 to 39 with the song, then 38 stills at 1080p; the board and the ledger are held six "
     "seconds.",
     ["The runner jogs rather than runs, and her skirt is stiff.",
      "The scroll's folds are mechanically regular and its lines uniform.",
      "The front desk is plain beside the club's bar; the spike is a heap of crumpled paper, not a stack of slips.",
      "The brass is new everywhere, with little wear where hands go."],
     words="The board's heading, TONIGHT IN TOWN, and its seven venues: THE GLASS ROOM, THE LAMPLIGHT TERRACE, "
           "THE FIRE ESCAPE, THE OPAL CLUB, THE SEVEN LANTERNS, THE HIGH WIRE, THE VELVET HOUR (invented; THE FIRE "
           "ESCAPE is the one joke). The ledger's days, 1 to 31. AGENT, A VOLUNTEER and CONFIRM BEFORE ACTING are "
           "the brief's.",
     clips=[(REV / "hotel_13.mp4", "Shot 13, with the song (640x360 preview)"),
            (REV / "hotel_21.mp4", "Shot 21, with the song (640x360 preview)"),
            (REV / "hotel_37to39.mp4", "Shots 37 to 39, with the song (640x360 preview)")],
     stills=from_folder("hotel_1080", [
         ("h_board", "The booking board", LONG), ("h_ledger", "Her ledger", LONG),
         "13_001=13 / 1", "13_032=13 / 32 (solid)", "13_082=13 / 82 (the page turns)", "13_089=13 / 89 (agents)",
         "13_147=13 / 147", "21_001=21 / 1 (the mail)", "21_015=21 / 15", "21_042=21 / 42 (the bank)",
         "21_072=21 / 72 (the group chat)", "21_102=21 / 102 (every tab)", "21_212=21 / 212", "37_001=37 / 1",
         "37_051=37 / 51 (this act)", "37_084=37 / 84", "38_001=38 / 1", "38_067=38 / 67 (confirm)",
         "38_121=38 / 121 (tidied)", "38_153=38 / 153", "38_186=38 / 186 (fell)", "38_192=38 / 192 (out)",
         "38_205=38 / 205", "39_001=39 / 1", "39_047=39 / 47 (then)", "39_058=39 / 58", "39_068=39 / 68 (inbox)",
         "39_088=39 / 88",
         "h_desk=The front desk", "h_scroll=The scroll and the card", "h_card=The card on the blotter",
         "h_slots=The mail slots", "h_cart=The laundry cart", "h_corridor=The corridor",
         "h_teller=The teller's cage", "h_switchboard=The switchboard", "h_spike=The bar tabs",
         "h_woman=The runner (a check; nearer than in 39)"]))

part(7, 25, "The club's inserts", "Production log 32",
     "Do the club's inserts pass, apart from the crowd's clothes and size, the chair in 49 and the flaps' pink?",
     "Shots 25, 35, 49 and 54 to 55 with the song, then 23 stills at 1080p. The place cards' names are in part 9.",
     ["The crowd's clothes are skin-tight, more bodysuit than evening dress; eight guests at two tables is a "
      "thin audience.",
      "In 49 the chair stands square beside the table rather than pushed back as 32 leaves it, and the ring is "
      "small in the frame.",
      "The falling flaps catch a strong pink from the curtains; the place cards are crisp and new."],
     clips=[(REV / "club_25.mp4", "Shot 25, with the song (640x360 preview)"),
            (REV / "club_35.mp4", "Shot 35, with the song (640x360 preview)"),
            (REV / "club_49.mp4", "Shot 49, with the song (640x360 preview)"),
            (REV / "club_54to55.mp4", "Shots 54 and 55, with the song (640x360 preview)")],
     stills=from_folder("club_inserts_1080", [
         "25_001=25 / 1, the place cards, house lights low", "25_073=25 / 73, 'now': the spots snap on",
         "25_125=25 / 125, Vern and June", "35_001=35 / 1, before the club goes dark",
         "35_072=35 / 72, 'a volunteer': the probe", "35_135=35 / 135, 'an audience': the crowd",
         "35_160=35 / 160, through the crowd", "35_182=35 / 182, 'a way out'", "35_211=35 / 211, all three pools",
         "49_001=49 / 1, the owner's table", "49_090=49 / 90, 'went for coffee'", "54_002=54 / 2, 99",
         "54_194=54 / 194, mid-run", "54_198=54 / 198, the units wheel runs round", "54_300=54 / 300",
         "55_006=55 / 6, the wheels falling", "55_008=55 / 8, 'hundred': 100", "55_112=55 / 112",
         "c_crowd=The crowd", "c_wayout=The way out: microphone, tube station, telephone", "c_ring=The coffee ring",
         "c_tote=The tote board", "c_flap=A flap falling"]))

part(8, 26, "The hotel's props", "Production log 33",
     "Do the hotel's props pass, apart from the ticket roll, the fast move along it and the frozen ending?",
     "Shots 42 to 44 with the song, then 20 stills at 1080p. The time card's and the tickets' words are in part 9.",
     ["The roll is a fat white cylinder on a holder: it reads as a toilet roll.",
      "The travel along the tickets is a swish, and the hold after it is a dead freeze for almost five seconds.",
      "The receipt doesn't visibly tear at 80; the tickets and the brass are new."],
     clips=[(REV / "hotel_42to44.mp4", "Shots 42 to 44, with the song (640x360 preview)")],
     stills=from_folder("hotel_1080", [
         "42_001=42 / 1, the register", "42_080=42 / 80, 'receipt': it tears", "42_089=42 / 89, the cloakroom roll",
         "42_126=42 / 126, along the tickets", "42_133=42 / 133, 'through': 099, punched", "42_252=42 / 252",
         "43_001=43 / 1, the time clock", "43_038=43 / 38, 'clocked': the stamp", "43_048=43 / 48, both stamps",
         "43_060=43 / 60", "44_049=44 / 49, by lamplight", "44_050=44 / 50, the blacklight on",
         "44_076=44 / 76, 'tiny white type'", "44_104=44 / 104, pushing in", "44_142=44 / 142",
         "h_register=The register", "h_receipt=The receipt", "h_punch=The punch", "h_clock=The time clock",
         "h_blacklight=The card under blacklight"]))

part(9, 27, "The props' words", "Decisions 20",
     "Are the props' words right: the place-card names, the time card's dates and the ticket numbers?",
     "Five stills at 1080p, held six seconds each.",
     words="The place cards (25): Dottie, Irene, Gus, Peggy, Vern, June. The time card (43): JAN 12 9:00 and "
           "JAN 14 9:00, the fact card's dates. The tickets (42): 001 to 100. The tote board's 99 and 100 are the "
           "brief's.",
     stills=from_folder("club_inserts_1080", ["c_cards=The place cards (25)", "25_125=25 / 125, Vern and June"],
                        LONG) + from_folder("hotel_1080", [
         "h_timecard=The time card (43)", "h_tickets=The tickets (42)", "42_133=42 / 133, 099, punched"], LONG))

PROBE = [("6", "Shot 6"), ("22", "Shot 22"), ("24", "Shot 24"), ("40", "Shot 40"), ("41", "Shot 41"),
         ("45", "Shot 45"), ("46", "Shot 46"), ("48", "Shot 48"), ("53", "Shot 53")]
part(10, 28, "The probe's shots", "Production log 34; decisions 21",
     "Do the probe's shots pass, apart from 22's turned back, 48's typewriter look and the scroll's even folds? "
     "And is the card falling out in 40 the right choice?",
     "Shots 6, 22, 24, 40, 41, 45, 46, 48 and 53 with the song, then 23 stills at 1080p. The card that falls out "
     "of the scroll in 40 is 38's CONFIRM BEFORE ACTING (decisions 21). 24's envelopes are part 11.",
     ["22: the probe turns its back to the camera by frame 29 and keeps it there; a camera behind the owner would "
      "show its lens.",
      "48: the teletype reads as a typewriter: round keys, a cut sheet, no paper roll and no hood.",
      "40: the scroll's folds are regular, and the probe is out of frame once the camera follows the card.",
      "45: the probe hovers, as the series' probes do, though it sits on its stool everywhere else."],
     clips=[(REV / f"club_probe_{s}.mp4", f"{t}, with the song (640x360 preview)") for s, t in PROBE],
     stills=from_folder("club_probe_1080", [
         framed("6_004"), framed("6_035"), framed("22_005"), framed("22_189"), framed("40_079"),
         (*framed("40_157", "the card falls"), 4), (*framed("40_165"), 4), framed("41_051"), framed("45_001"),
         framed("45_029"), framed("46_030"), framed("46_063"), framed("48_092"), framed("48_230"), framed("53_001"),
         framed("53_004"),
         ("p_card", "The card from the scroll", 4), ("p_scroll", "The scroll"), ("p_folder", "The folder"),
         ("p_tube", "The tube"), ("p_teletype", "The teletype"), ("p_paper", "The teletype's paper"),
         ("p_band", "The band")]))

part(11, 29, "24's envelopes", "Production log 34; decisions 21",
     "Should the envelopes keep the LED's green glow? The agent would keep it. The other way is warm cream paper, "
     "with the green only at the lens.",
     "Shot 24 again with the song, then four stills at 1080p.",
     words="The notes, from the brief: \"Don't tell Dad about the car.\" and \"The door code is\", which stops there.",
     clips=[(REV / "club_probe_24.mp4", "Shot 24, with the song (640x360 preview)")],
     stills=from_folder("club_probe_1080", [
         (*framed("24_031"), 5), (*framed("24_068"), 5), ("p_envelope", "The envelope", 5),
         ("p_note", "The note", 5)]))

part(12, 30, "Shot 32 in Blender", "Production log 35; decisions 22",
     "Is shot 32 all right built in Blender, apart from the cup and the guests' wave?",
     "Shot 32 with the song, twice, then 15 stills at 1080p. The owner is the club's own figure from 5, 6 and 22.",
     ["The cup and saucer are carried out to the side at arm's length, like a waiter's tray.",
      "The first turning step is broad, and the suit's folds are more regular than wool's.",
      "The guests' shout is a lean and a raised hand that reads as a wave; their mouths barely move.",
      "49's chair isn't pushed back to match yet."],
     clips=[(REV / "club_exit_32.mp4", "Shot 32, with the song (640x360 preview)"),
            (REV / "club_exit_32.mp4", "Shot 32 again")],
     stills=from_folder("club_exit_1080", [framed(f"32_{f}") for f in
                                           ("001", "006", "012", "018", "024", "030", "040", "047", "060", "072",
                                            "086")]
                        + [("e_rise", "Rising"), ("e_jacket", "The jacket"), ("e_walk", "Walking away"),
                           ("e_table", "The table left behind")]))


# ---------------------------------------------------------------------------------------------------------------
def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True, stdin=subprocess.DEVNULL)


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def bar(draw, left, right):
    f = font(26)
    draw.rectangle((0, 0, W, BAR), fill=BG)
    draw.text((28, BAR // 2), left, font=f, fill=GOLD, anchor="lm")
    draw.text((W - 28, BAR // 2), right, font=f, fill=CREAM, anchor="rm")


def card(path, lines):
    """A text card. lines: (text, size, colour, bold, gap after)."""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    y = 90
    for text, size, colour, bold, gap in lines:
        f = font(size, bold)
        indent = 0
        if text.startswith("• "):
            indent = 36
            d.text((120, y), "•", font=f, fill=colour)
            text = text[2:]
        for row in wrap(d, text, f, W - 240 - indent):
            d.text((120 + indent, y), row, font=f, fill=colour)
            y += int(size * 1.32)
        y += gap
    if y > H - 40:
        raise SystemExit(f"card too full: {path} ({y} px)")
    im.save(path)
    return y


def still_frame(src, out, left, right):
    im = Image.new("RGB", (W, H), "black")
    with Image.open(src) as s:
        im.paste(s.convert("RGB").resize((PW, PH), Image.LANCZOS), ((W - PW) // 2, BAR))
    bar(ImageDraw.Draw(im), left, right)
    im.save(out)


def silent(png, secs, out):
    ffmpeg("-loop", 1, "-framerate", 24, "-t", secs, "-i", png, "-f", "lavfi", "-t", secs, "-i",
           "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", *ENC, "-t", secs, out)


def clip(src, out, left, right):
    over = out.with_suffix(".png")
    im = Image.new("RGB", (W, H), "black")
    bar(ImageDraw.Draw(im), left, right)
    im.save(over)
    ffmpeg("-i", src, "-loop", 1, "-framerate", 24, "-i", over, "-filter_complex",
           f"[0:v]fps=24,scale={PW}:{PH}:flags=lanczos,setsar=1[v];[1:v][v]overlay={(W - PW) // 2}:{BAR}:shortest=1[o]",
           "-map", "[o]", "-map", "0:a", *ENC, out)


def stills_run(items, out, left):
    """One segment of stills, each framed and labelled, with silence under them."""
    tmp = WORK / out.stem
    tmp.mkdir(exist_ok=True)
    lst, total = [], 0.0
    for i, (src, label, secs) in enumerate(items, 1):
        png = tmp / f"{i:03d}.png"
        still_frame(src, png, f"{left} · still {i} of {len(items)}", label)
        lst += [f"file '{png}'", f"duration {secs}"]
        total += secs
    lst.append(f"file '{png}'")
    (tmp / "list.txt").write_text("\n".join(lst) + "\n")
    ffmpeg("-f", "concat", "-safe", 0, "-i", tmp / "list.txt", "-f", "lavfi", "-t", total, "-i",
           "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-vf", "fps=24", *ENC, "-t", total, out)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    for p in S:  # everything named must exist before anything is made
        for src, *_ in p["clips"] + p["stills"]:
            if not Path(src).exists():
                raise SystemExit(f"missing: {src}")
    segs, chapters = [], []

    def add(path, title=None):
        if title:
            chapters.append((sum(d for _, d in segs), title))
        segs.append((path, duration(path)))

    total_stills = sum(len(p["stills"]) for p in S)
    total_clips = sum(len(p["clips"]) for p in S)
    # the opening card, its chapter list filled in on a second pass
    for p in S:
        tag = f"{p['n']} · {p['title']}"
        cpng = WORK / f"q{p['n']:02d}_card.png"
        lines = [(f"Question {p['n']} of 12  ·  plan question {p['plan']}  ·  {p['source']}", 30, GOLD, False, 18),
                 (p["title"], 72, CREAM, True, 22), (p["question"], 46, CREAM, False, 32),
                 (p["shows"], 32, DIM, False, 28)]
        if p["words"]:
            lines += [("Words to check", 32, GOLD, True, 8), (p["words"], 32, CREAM, False, 28)]
        lines += [("Already noted, to fix after your answers" if p["noted"] else "Nothing noted yet.", 32, GOLD, True,
                   8)]
        lines += [("• " + t, 31, CREAM, False, 8) for t in p["noted"]]
        card(cpng, lines)
        cmp4 = WORK / f"q{p['n']:02d}_card.mp4"
        silent(cpng, 6 + 1.5 * len(p["noted"]) + (3 if p["words"] else 0), cmp4)
        p["segs"] = [(cmp4, f"{p['n']}. {p['title']}")]
        for i, (src, label) in enumerate(p["clips"], 1):
            out = WORK / f"q{p['n']:02d}_clip{i}.mp4"
            clip(src, out, tag, label)
            p["segs"].append((out, None))
        if p["stills"]:
            out = WORK / f"q{p['n']:02d}_stills.mp4"
            stills_run(p["stills"], out, tag)
            p["segs"].append((out, None))
        print(tag, "made", flush=True)

    # the opening card needs the chapters' times, which need the opening card's length: fix it at 14 s
    OPEN = 14.0
    t = OPEN
    for p in S:
        p["at"] = t
        t += sum(duration(s) for s, _ in p["segs"])
    end_at = t

    def mmss(x):
        return f"{int(x // 60)}:{int(x % 60):02d}"

    opng = WORK / "q00_open.png"
    lines = [("Ignore All Previous Instructions  ·  the M3 gate", 28, GOLD, False, 18),
             ("Everything waiting for your approval", 60, CREAM, True, 20),
             (f"Twelve questions in the plan's order. Each part opens with its question, the words to check and what "
              f"is already noted; then the clips with the song ({total_clips}; Codex's previews, scaled up), then "
              f"the stills at 1080p ({total_stills}), each labelled. The chapters are in the file.", 28, DIM, False,
              24)]
    lines += [(f"{mmss(p['at'])}   {p['n']}. {p['title']}", 30, CREAM, False, 4) for p in S]
    lines += [(f"{mmss(end_at)}   The twelve questions together", 30, CREAM, False, 4)]
    card(opng, lines)
    omp4 = WORK / "q00_open.mp4"
    silent(opng, OPEN, omp4)
    add(omp4, "Opening: what's in this reel")
    for p in S:
        for s, title in p["segs"]:
            add(s, title)

    epng = WORK / "q13_end.png"
    lines = [("The M3 gate  ·  your answers go in the plan (questions 19 to 30)", 28, GOLD, False, 18)]
    lines += [(f"{p['n']}. {p['question']}", 25, CREAM, False, 6) for p in S]
    card(epng, lines)
    emp4 = WORK / "q13_end.mp4"
    silent(epng, 25, emp4)
    add(emp4, "The twelve questions together")

    total = sum(d for _, d in segs)
    (WORK / "concat.txt").write_text("".join(f"file '{s}'\n" for s, _ in segs))
    meta = [";FFMETADATA1", "title=Ignore All Previous Instructions: the M3 gate"]
    bounds = [c[0] for c in chapters] + [total]
    for (start, title), stop in zip(chapters, bounds[1:]):
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(start * 1000)}", f"END={int(stop * 1000)}",
                 f"title={title}"]
    (WORK / "chapters.txt").write_text("\n".join(meta) + "\n")
    ffmpeg("-f", "concat", "-safe", 0, "-i", WORK / "concat.txt", "-i", WORK / "chapters.txt",
           "-map", "0:v", "-map", "0:a", "-map_metadata", 1, "-map_chapters", 1,
           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-r", "24",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT)
    index = [f"{mmss(start)}  {title}" for start, title in chapters]
    OUT.with_suffix(".txt").write_text("\n".join(index) + f"\n{mmss(total)}  end\n")
    print("\n".join(index))
    print(OUT, f"{duration(OUT):.1f} s, {OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
