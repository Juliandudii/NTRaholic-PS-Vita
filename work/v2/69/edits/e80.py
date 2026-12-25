# e80: corrected English in neutral texts (art/typos.tsv: single misspelled words; make_texts.py: grammar)
p='/home/user/ntraholic-vita-port/port/art/make_texts.py'; s=open(p).read()
new='''
# ---- slips in the game's own English: misspelled words (typos.tsv says where they stand), then grammar. Only neutral texts; what the sentences say stays the same
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "typos.tsv"), encoding="utf-8"):
    t, k, a, b = line.rstrip("\\n").split("\\t"); if (t, k, "en", "*") not in {r[:4] for r in OUT}: words(t, k, en=[(a, b)])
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
        "help_book/1": [("30 days otherwise DIE", "30 days, or you DIE")], "help_book/8": [("The new day save will cover the previous day save.", "The save of the day before is kept beside it.")],
        "help_book/12": [("has contained", "contains"), ("1.The", "1. The"), ("on top has indicated", "on top shows")], "help_book/18": [("during night time(at", "at night (at"), ("at different time of a day", "at different times of the day")],
        "help_book/20": [("the mobile that Lilith borrow you. Different app have different functionalities.", "the phone that Lilith lent you. Different apps do different things.")], "help_book/23": [("In different time of the day you", "At different times of the day, you")],
        "help_book/28": [("the inventories you bought", "the things you have bought")], "help_book/34": [("A wore doll handed down from the ancient time", "A worn doll handed down from ancient times")],
        H + "41": [("a evil smile", "an evil smile")], H + "69": [("shota's", "Shota's")], H + "137": [("taken your live", "taken your life")], H + "172": [("have read the", "have read")], H + "176": [("back to Day2 in hot spring hotel", "back to day 2 at the hot spring hotel")],
        H + "185": [("have read the", "have read"), ("increased(+ 1 extra", "increased (+1 extra")], H + "213": [("3 Mistakes makes Game Over", "Three mistakes and the game is over")], H + "226": [("Potion that help you", "Potion that helps you")],
        H + "228": [("Grant access to the Gym", "Grants access to the gym")], H + "234": [("boosts up your", "boosts your")], "item/4": [("boost up your", "boost your")], H + "236": [("glove that help you to keep", "glove that helps you to keep"), ("<b>steady </b>.", "<b>steady</b>.")],
        H + "242": [("in other's home", "in somebody else's home")], "hot_spring/106": [("Lady's hot", "Ladies' hot")], "hot_spring/108": [("Man's hot", "Men's hot"), ("Afternoon, midnight(Day", "afternoon, midnight (day")], "delivery/16": [("Deliver Distance", "Distance")],
        "switch_scene/3": [("Weekend is their couple time.", "The weekend belongs to the two of them.")], "switch_scene/14": [("a nice weather to have a tea", "nice weather for a tea")], "switch_scene/17": [("satisfying. you have made", "satisfying. You have made")],
        "balcony/9": [("It Seems Shota had heard", "It seems Shota has heard")], "nightmarket/16": [("It Seems Shota had seen", "It seems Shota has seen")], "balcony/14": [("in his balcony", "on his balcony")], "balcony/20": [("Shota will be noticed", "Shota will notice")],
        "nightmarket/2": [("How about come over and watch", "How about coming over to watch")], "message/9": [("How about come over and watch", "How about coming over to watch")], "nightmarket/35": [("left with frustration..", "left in frustration...")], "menu/25": [("Deisgner", "Designer")]}}
for t, cells in GRAMMAR.items():
    for k, pairs in cells.items(): words(t, k, en=pairs)
'''
i=s.index('\nif __name__ == "__main__":'); assert s.count('# ---- slips in the game')==0
open(p,'w').write(s[:i]+new+s[i:])
