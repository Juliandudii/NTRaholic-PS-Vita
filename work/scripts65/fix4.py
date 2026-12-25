P='/home/user/ntraholic-vita-port/port/'
def sub(f,a,b,n=1):
    s=open(P+f).read(); assert s.count(a)==n,(f,s.count(a),a[:80]); open(P+f,'w').write(s.replace(a,b))
sub('engine/life.cpp','{"garage", "Garage", "app_garage", "Garage: make the scooter better.", page_garage, none}','{"gear", "Gear", "app_gear", "Gear: better equipment for the deliveries.", page_garage, none}')
sub('engine/life.cpp','"Buy every part in the garage."','"Improve every piece of the gear fully."')
sub('engine/games.cpp','"Costs 5 parcels, gets you forward"','dash.c_str()')
sub('engine/games.cpp','"$1 for every 10 m, $20 for every parcel. You have 90 seconds."','"$1 for every 10 m, $20 for every parcel. You have " + std::to_string(90 + 10 * garage(G_TIME)) + " seconds."')
sub('engine/games.cpp','auto line = [&](float x, float ly, const char* glyph, char32_t icon, const char* s, const char* more) { key_at','const std::string dash = "Costs " + std::to_string(dash_price()) + " parcels, gets you forward"; auto line = [&](float x, float ly, const char* glyph, char32_t icon, const char* s, const char* more) { key_at')
