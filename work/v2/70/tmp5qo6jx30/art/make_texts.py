"""Writes tailor/texts.tsv: which words of the game's text tables the port changes so that the guides talk about the console's buttons.

Columns: table, key, language, old words, new words. "*" as old words replaces the whole cell (or adds a new row). {OK} and {BACK}
become the picture of the button that confirms / goes back on this console, {T} {S} {L} {R} {LS} {RS} {PAD} the others.
Only single words of the game's own sentences appear here; the complete sentences are the port's own."""
import ast
import os

LANG = ("en", "tw", "cn", "ja", "ko")
OUT = []


def words(table, key, **by):
    for l in LANG:
        for old, new in by.get(l, []): OUT.append((table, key, l, old, new))


def own(key, *cells, table="UITable"):
    for l, c in zip(LANG, cells): OUT.append((table, key, l, "*", c))


H = "home scene_ryunosuke/"
# ---- minigame guides
words("UITable", H + "43", en=[("click them", "tap them")], ja=[("クリック", "タップ")])
own(H + "117", "press", "按下", "按下", "押す", "누르기")
words("UITable", H + "215", en=[("Press the mouse buttons", "Tap the left and the right side")], tw=[("點擊滑鼠按鍵", "按下{L}和{R}")], cn=[("点击滑鼠按键", "按下{L}和{R}")], ja=[("マウスボタンをクリックして", "{L}と{R}を押して")], ko=[("마우스 버튼을 클릭하세요", "{L}{R} 버튼을 누르세요")])
own(H + "216", "Watch the picture and tap the side it shows, or press {L} or {R}.", "看著圖示，按下它指示的那一側：{L}或{R}。", "看着图示，按下它指示的那一侧：{L}或{R}。", "絵をよく見て、示された側の{L}か{R}を押せ。", "그림을 보고 표시된 쪽의 {L} 또는 {R}을 누르세요.")
words("UITable", H + "217", en=[("wrong click", "wrong press")], tw=[("點擊錯誤", "按錯")], cn=[("点击错误", "按错")], ja=[("クリックを間違える", "ボタンを間違える")], ko=[("클릭하면", "누르면")])
words("UITable", H + "252", en=[("click", "tap")], ja=[("クリック", "タップ")])
words("UITable", "hot_spring/93", en=[("Click", "Tap the")], ja=[("クリック", "タップ")], ko=[("클릭하여", "눌러")])
words("UITable", "hot_spring/95", en=[("Click", "Tap")], ja=[("クリック", "タップ")], ko=[("클릭하세요", "터치하세요")])
words("UITable", "hot_spring/97", en=[("pressing", "tapping")], ja=[("クリック", "タップ")])
words("UITable", "hot_spring/98", en=[("Click on", "Tap")], ja=[("クリック", "タップ")], ko=[("클릭하여", "터치하여")])
words("UITable", "hot_spring/101", en=[("Scroll the mouse wheel", "Drag on the right side, or press {L} and {R},")], tw=[("滾動滑鼠滾輪", "按{L}和{R}")], cn=[("滚动滑鼠滚轮", "按{L}和{R}")], ja=[("マウスホイールを回して", "{L}と{R}を押して")], ko=[("마우스 휠을 돌려", "{L}{R}을 눌러")])
words("UITable", "hot_spring/104", en=[("click", "tap")], ja=[("クリック", "タップ")], ko=[("클릭하면", "누르면")])
# ---- story lines that name the mouse
words("InkTable", "lilith_general_73", en=[("your mouse", "your finger")], tw=[("滑鼠", "手指")], cn=[("鼠标", "手指")], ja=[("マウス", "指")], ko=[("커서를 올리고 마우스를 돌려", "손가락을 대고 원을 그려")])
words("InkTable", "story0_397", en=[("Click", "Tap"), ("click", "tap")], ja=[("クリックし、", "タップし、"), ("クリックすると", "タップすると")], ko=[("클릭하면", "누르면")])
# ---- settings: the row for the window size becomes the speed of the pointer
for k in ("menu/26", "setting_phone/4"): own(k, "Pointer Speed", "游標速度", "光标速度", "ポインター速度", "포인터 속도")
# ---- the help book's mouse page becomes the controls page
own("help_book/7", "Controls", "操作方式", "操作方式", "操作方法", "조작 방법")
own("help_book/21", "Selects an option or an object. Tapping the screen does the same.", "選擇選項或物件，點觸螢幕也可以。", "选择选项或对象，点击屏幕也可以。", "選択肢や対象を選びます。画面のタッチでも同じです。", "선택지나 오브젝트를 선택합니다. 화면을 터치해도 됩니다.")
own("vita/1", "Goes back or closes a window.", "返回或關閉視窗。", "返回或关闭窗口。", "戻る、またはウィンドウを閉じます。", "뒤로 가거나 창을 닫습니다.")
own("vita/2", "Moves the pointer.", "移動游標。", "移动光标。", "ポインターを動かします。", "포인터를 움직입니다.")
own("vita/3", "Jumps from button to button.", "在按鈕之間移動。", "在按钮之间移动。", "ボタンからボタンへ移動します。", "버튼 사이를 이동합니다.")
own("help_book/30", "Moves the camera. In some situations it stays in place.", "移動遊戲視角，不過在某些情況下，視角會被鎖定。", "移动游戏视角，不过在某些情况下，视角会被锁定。", "カメラを動かします。場面によっては動かせません。", "카메라를 움직입니다. 상황에 따라 움직일 수 없습니다.")
own("vita/4", "Zooms out and in, or scrolls a list. Pinching the screen zooms, too.", "縮小和放大，或捲動清單。雙指縮放也可以。", "缩小和放大，或滚动列表。双指缩放也可以。", "縮小と拡大、リストのスクロール。ピンチ操作でも拡大・縮小。", "축소와 확대, 목록 스크롤. 두 손가락으로도 확대·축소합니다.")
own("vita/5", "Stories: {S} skips ahead, {T} shows the next line.", "劇情：{S}跳過，{T}顯示下一句。", "剧情：{S}跳过，{T}显示下一句。", "ストーリー：{S}でスキップ、{T}で次のセリフ。", "스토리: {S} 건너뛰기, {T} 다음 대사.")
own("vita/6", "START opens the settings, SELECT opens this help.", "START 開啟設定，SELECT 開啟這個說明。", "START 打开设置，SELECT 打开这个说明。", "STARTで設定、SELECTでこのヘルプを開きます。", "START는 설정, SELECT는 이 도움말을 엽니다.")

# ---- slips in the game's own English: misspelled words (typos.tsv says where they stand), then grammar. Only neutral texts; what the sentences say stays the same
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "typos.tsv"), encoding="utf-8"):
    t, k, a, b = line.rstrip("\n").split("\t")
    if (t, k, "en", "*") not in {r[:4] for r in OUT}: words(t, k, en=[(a, b)])  # the port has its own sentence there
GRAMMAR = {
    "ScriptTable": {
        "gym_script_32": [("have a work out", "work out")], "gym_script_39": [("have a work out", "work out")],
        "notice_check_38": [("New Item Arrive E-DAY", "A new item has arrived on E-Day")], "notice_check_40": [("New tattoo lit up", "A new tattoo has lit up")],
        "notice_check_56": [("at night..?", "at night?")], "notice_check_72": [("bet,but", "bet, but")], "notice_check_88": [("I got an evil", "I've got an evil"), ("in the night market", "at the night market")],
        "notice_check_94": [("You got the invitation to access to Chiho's Home!", "You've been invited to Chiho's home!")],
        "rani_38": [("special eyedrop on", "special eyedrops on")], "rani_70": [("hungry, Call", "hungry. Call")], "rani_92": [("in mid-night", "at midnight")], "rani_103": [("Congratulation.", "Congratulations!")],
        "rani_106": [("Please continue.", "This isn't the end yet. The Hints app on your phone knows what comes next.")],
        "chiho_open_home_total_24": [("a nice weather to have a tea", "nice weather for a tea")], "chiho_open_home_total_31": [("for a dinner. Time for boy's talk", "for dinner. Time for a boys' talk")],
        "chiho_text_knock_home_24": [("I am clean up the house", "I am cleaning the house")], "go_park_23": [("during the morning", "in the morning")], "knock_chiho_home_57": [("Weekend is their couple time.", "The weekend belongs to the two of them.")],
        "lamen_door_65": [("some Ramen and your stamina recover", "some ramen and got your stamina back")], "message_response_system_54": [("How about come over to watch some netflix", "How about coming over to watch some Netflix")],
        "seat_arrow_izakaya_71": [("Chiho to Alley while Shota is having business dinner", "Chiho to the alley while Shota is at his business dinner")], "sou_19": [("She is piss off", "She got pissed off")]},
    "UITable": {
        H + "137": [("a", "b")], "help_book/1": [("30 days otherwise DIE", "30 days, or you DIE")], "help_book/8": [("This is an<", "This is the<"), (", it will save your progress", ". It saves your progress"), ("The new day save will cover the previous day save.", "The save of the day before is kept beside it.")],
        "help_book/12": [("has contained", "contains"), ("1.The", "1. The"), ("on top has indicated", "on top shows")], "help_book/18": [("during night time(at", "at night (at"), ("at different time of a day", "at different times of the day")],
        "help_book/20": [("the mobile that Lilith borrow you. Different app have different functionalities.", "the phone that Lilith lent you. Different apps do different things.")], "help_book/23": [("In different time of the day you", "At different times of the day, you")],
        "help_book/28": [("the inventories you bought", "the things you have bought")], "help_book/34": [("> It will be helpful when you lose your direction<", ">It will help when you don't know what to do next<"), ("A wore doll handed down from the ancient time", "A worn doll handed down from ancient times")],
        H + "41": [("a evil smile", "an evil smile")], H + "69": [("Tears dropped down Chiho's cheek.", "Tears ran down Chiho's cheeks."), ("shota's", "Shota's")], H + "137": [("punch on your face and moved away...", "punch in the face and moved out..."), ("taken your live", "taken your life")], H + "172": [("have read the", "have read")], H + "176": [("back to Day2 in hot spring hotel", "back to day 2 at the hot spring hotel")],
        H + "185": [("have read the", "have read"), ("increased(+ 1 extra", "increased (+1 extra")], H + "213": [("3 Mistakes makes Game Over", "Three mistakes and the game is over")], H + "226": [("Potion that help you", "Potion that helps you")],
        H + "228": [("Grant access to the Gym", "Grants access to the gym")], H + "234": [("boosts up your", "boosts your")], "item/4": [("boost up your", "boost your")], H + "236": [("glove that help you to keep", "glove that helps you to keep"), ("<b>steady </b>.", "<b>steady</b>.")],
        H + "242": [("in other's home", "in somebody else's home")], "hot_spring/106": [("Lady's hot", "Ladies' hot")], "hot_spring/108": [("Man's hot", "Men's hot"), ("Afternoon, midnight(Day", "afternoon, midnight (day")], "delivery/16": [("Deliver Distance", "Distance")],
        "switch_scene/3": [("Weekend is their couple time.", "The weekend belongs to the two of them.")], "switch_scene/14": [("a nice weather to have a tea", "nice weather for a tea")], "switch_scene/17": [("a small amount of money $300", "a small amount of money: $300"), ("satisfying. you have made", "satisfying. You have made")],
        "balcony/9": [("It Seems Shota had heard", "It seems Shota has heard")], "nightmarket/16": [("It Seems Shota had seen", "It seems Shota has seen")], "balcony/14": [("in his balcony", "on his balcony")], "balcony/20": [("Shota will be noticed", "Shota will notice")],
        "nightmarket/2": [("How about come over and watch", "How about coming over to watch")], "message/9": [("How about come over and watch", "How about coming over to watch")], "nightmarket/35": [("left with frustration..", "left in frustration...")], "menu/25": [("Deisgner", "Designer")],
        "help_book/19": [("The icons at the middle indicates the status of Chiho, in 3 dimensions.", "The icons in the middle show Chiho's state in three values."), ("if they reached to a certain level", "when they reach a certain level"), ("bottom icons are the black magic/skill", "icons at the bottom are the black magic skills"), ("skill can be unlocked", "skills can be unlocked")],
        "help_book/25": [("The icons at the middle indicates the status of Chiho, in 3 dimensions.", "The icons in the middle show Chiho's state in three values."), ("if they reached to a certain level", "when they reach a certain level"), ("bottom icons are the black magic/skill", "icons at the bottom are the black magic skills"), ("skill can be unlocked", "skills can be unlocked"), ("by increasing Chiho's three dimensions", "by raising these three values")],
        "help_book/27": [("These are the stamina and money.", "These are your stamina and money."), ("Every activity has its own consumption of money and Stamina.", "Every activity costs some of them.")],
        "help_book/31": [("The Left arrow will take you outside and the right one will take you to balcony.", "The left arrow takes you outside, the right one to the balcony.")],
        "help_book/3": [("fairy-tales have", "fairy tales have"), ("this is no fairy-tale", "this is no fairy tale.")],
        "help_book/33": [("help during other days but that will cause extra cost", "help on other days, but that costs extra")],
        "home scene_ryunosuke/104": [("is upset and left the house..", "was upset and left the house.")],
        "home scene_ryunosuke/115": [("disappears from that day on and the Chiho couple inherit his apartments. After a few years...", "disappears that day, and Chiho and Shota inherit his apartments. A few years later...")],
        "home scene_ryunosuke/146": [("You had been drinking too much and had slept for a long time..", "You had too much to drink and slept for a long time...")],
        "home scene_ryunosuke/152": [("Count Down*: 5 days before the bet.", "Countdown: 5 days until the bet ends.")],
        "nightmarket/47": [("Count Down*: 5 days before the bet.", "Countdown: 5 days until the bet ends.")],
        "home scene_ryunosuke/160": [("each others", "each other's")],
        "home scene_ryunosuke/200": [("that the output <", "that the output gesture <"), ("</color> the output.", "</color> the gesture in the bubble.")],
        "home scene_ryunosuke/83": [("has always been dreaming of visiting", "had always dreamed of visiting")],
        "home scene_ryunosuke/244": [("These eyedrops allow its user to read the mind of others and their deepest desire. With the help of it, you", "These eye drops show you what others think and most desire. With them, you")],
        "switch_scene/18": [("workout(+2", "workout (+2")],
        "switch_scene/4": [("week:)", "week :)")],
        "nightmarket/23": [("a very great time", "a great time")]}}
for node in ast.walk(ast.parse(open(os.path.abspath(__file__), encoding="utf-8").read())):  # Python itself silently forgets the first of two equal keys
    if isinstance(node, ast.Dict):
        keys = [eval(compile(ast.Expression(k), "key", "eval"), {"H": H}) for k in node.keys]
        assert len(set(keys)) == len(keys), sorted(k for k in set(keys) if keys.count(k) > 1)
for t, cells in GRAMMAR.items():
    for k, pairs in cells.items(): words(t, k, en=pairs)

if __name__ == "__main__":
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tailor", "texts.tsv")
    with open(p, "w", encoding="utf8", newline="\n") as f:
        for r in OUT:
            assert not any("\t" in c or "\n" in c or '"' in c for c in r), r
            f.write("\t".join(r) + "\n")
    print(len(OUT), "changes")
