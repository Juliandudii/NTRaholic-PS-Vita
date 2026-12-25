import re
p='/home/user/ntraholic-vita-port/port/art/make_texts.py'; s=open(p,encoding='utf-8').read()
ADD={
"help_book/19":[("The icons at the middle indicates the status of Chiho, in 3 dimensions.","The icons in the middle show Chiho's state in three values."),("if they reached to a certain level","when they reach a certain level"),("bottom icons are the black magic/skill","icons at the bottom are the black magic skills"),("skill can be unlocked","skills can be unlocked")],
"help_book/25":[("The icons at the middle indicates the status of Chiho, in 3 dimensions.","The icons in the middle show Chiho's state in three values."),("if they reached to a certain level","when they reach a certain level"),("bottom icons are the black magic/skill","icons at the bottom are the black magic skills"),("skill can be unlocked","skills can be unlocked"),("by increasing Chiho's three dimensions","by raising these three values")],
"help_book/27":[("These are the stamina and money.","These are your stamina and money."),("Every activity has its own consumption of money and Stamina.","Every activity costs some of them.")],
"help_book/31":[("The Left arrow will take you outside and the right one will take you to balcony.","The left arrow takes you outside, the right one to the balcony.")],
"help_book/34":[("> It will be helpful when you lose your direction<",">It will help when you don't know what to do next<")],
"help_book/3":[("fairy-tales have","fairy tales have"),("this is no fairy-tale","this is no fairy tale.")],
"help_book/33":[("help during other days but that will cause extra cost","help on other days, but that costs extra")],
"help_book/8":[("This is an<","This is the<"),(", it will save your progress",". It saves your progress")],
"home scene_ryunosuke/104":[("is upset and left the house..","was upset and left the house.")],
"home scene_ryunosuke/115":[("disappears from that day on and the Chiho couple inherit his apartments. After a few years...","disappears that day, and Chiho and Shota inherit his apartments. A few years later...")],
"home scene_ryunosuke/137":[("punch on your face and moved away...","punch in the face and moved out...")],
"home scene_ryunosuke/146":[("You had been drinking too much and had slept for a long time..","You had too much to drink and slept for a long time...")],
"home scene_ryunosuke/152":[("Count Down*: 5 days before the bet.","Countdown: 5 days until the bet ends.")],
"nightmarket/47":[("Count Down*: 5 days before the bet.","Countdown: 5 days until the bet ends.")],
"home scene_ryunosuke/160":[("each others","each other's")],
"home scene_ryunosuke/200":[("that the output <","that the output gesture <"),("</color> the output.","</color> the gesture in the bubble.")],
"home scene_ryunosuke/83":[("has always been dreaming of visiting","had always dreamed of visiting")],
"home scene_ryunosuke/69":[("Tears dropped down Chiho's cheek.","Tears ran down Chiho's cheeks.")],
"home scene_ryunosuke/244":[("These eyedrops allow its user to read the mind of others and their deepest desire. With the help of it, you","These eye drops show you what others think and most desire. With them, you")],
"switch_scene/17":[("a small amount of money $300","a small amount of money: $300")],"switch_scene/18":[("workout(+2","workout (+2")],"switch_scene/4":[("week:)","week :)")],"nightmarket/23":[("a very great time","a great time")]}
i=s.index('    "UITable": {',s.index('GRAMMAR = {')); j=s.index('\nfor t, cells in GRAMMAR'); block=s[i:j]; new=[]
lit=lambda q: '('+repr(q[0]).replace("'",'"',0)+', '+repr(q[1])+')'
def quote(t): return '"'+t+'"' if '"' not in t else repr(t)
for k,pairs in ADD.items():
    t=', '.join('(%s, %s)'%(quote(a),quote(b)) for a,b in pairs); m='"%s": [('%k
    if m in block: assert block.count(m)==1; block=block.replace(m,'"%s": [%s, ('%(k,t)); print('added to',k)
    else: new.append('"%s": [%s]'%(k,t))
assert block.rstrip().endswith('}}'); b=block.rstrip()[:-2]; block=b+',\n        '+',\n        '.join(new)+'}}'+block[len(block.rstrip()):]
s=s[:i]+block+s[j:]; open(p,'w',encoding='utf-8').write(s); print('new cells',len(new))
