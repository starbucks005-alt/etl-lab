import json,sys; P=sys.argv[1]
n=[0.1119,-.6567,.7458]
t={"title":"Try it","about":"Turn his head, open the cabinet","show":"world","format":"4.159","physics":8,"result":"illustrated","place":"living_room","design":{"fixed":True},
 "joints":{"door_open":{"friction":"0.03 N·m"},"coin_turn":{"friction":"0.05 N·m"},"head_turn":{"friction":"0.02 N·m"}},
 "camera":{"from":["50 deg","16 deg"],"at":[0,"-10 mm","105 mm"],"span":"640 mm"},
 "scenes":[{"title":"Look around","duration":"6 s","expect":[],"inputs":[],"steps":[{"t":"0.5 s","for":"1.2 s","drive":"head_turn","to":"28 deg","button":"Look right"},{"t":"2.3 s","for":"1.8 s","drive":"head_turn","to":"-28 deg","button":"Look left"},{"t":"4.6 s","for":"1.2 s","drive":"head_turn","to":"0 deg","button":"Look ahead"}]},
  {"title":"Open the cabinet","duration":"5 s","expect":[],"inputs":[],"camera":{"from":["68 deg","10 deg"],"at":[0,"-10 mm","85 mm"],"span":"600 mm"},"steps":[{"t":"0.5 s","for":"1 s","drive":"coin_turn","to":"90 deg","button":"Turn the coin lock"},{"t":"1.8 s","for":"1.6 s","drive":"door_open","to":"88 deg","button":"Open the door"}]}]}
body=['body_black','body_tan','body_brown','body_copper']; head=['head_black','head_tan','head_brown','head_copper']; pp=lambda L:[x+'.part' for x in L]
mk=lambda parts,title,note:{"parts":pp(parts),"inputs":["method = print"],"steps":[{"title":title,"note":note,"do":"printer_3d"}]}
b={"title":"Build it","about":"Print the pieces and put him together","show":"build","format":"4.159",
 "buy":[{"name":"PLA in black, tan, brown, copper, green and red","parts":pp(body+head+['hub','box','box_waves','nose_end','nose_waves','tail_end','tail_waves','door','door_letters','lock','lock_tongue','shelf','turf_lid','bowl','reader_holder','dinner_bed','dinner_crust','dinner_pepperoni','food_box','food_box_back']),"note":"Silk copper for the metal. About 900 g in all, before supports and color changes. The mini dinner also uses a crust color."},
  {"name":"Quick-set concrete, about 1 cup","note":"For the two weight pockets beside the reader."},
  {"name":"Stick-on rubber feet, about 1/2 inch (12 mm) wide","count":4,"note":"Under the box corners."},
  {"name":"Plug-in jumper wires and a servo extension lead","note":"For the head servo and the reader. Everything plugs in."},
  {"name":"Thin foam strip","note":"Packs the round board so it cannot rattle."},
  {"name":"White paper stickers","note":"One for the food name, one for the code on each food box."}],
 "tools":["2 mm hex key","Small Phillips screwdriver","A coin","Side cutters"],
 "before":[{"title":"Do not print yet","note":"Every file waits for the safety check of the design.\nThe lid, bowl and reader holder also wait for the real reader, due January 14."},
  {"title":"Measure the real parts","note":"Measure the head servo, the reader, the round board in its case and the USB-C socket.\nIf one is bigger than its stand-in here, the piece that holds it has to change first."}],
 "making":[mk(body,"Print his body standing up","Paws on the bed. 0.2 mm layers, 4 walls, 20% infill.\nSupports under the belly, chin side and tail. Brim on the paws.\nUse the painted file, so the fur and copper come out in one print."),
  mk(head,"Print his head on the neck cut","Flat neck face on the bed. 0.2 mm layers, 3 walls, 10% infill, supports on.\nUse the painted file."),
  mk(['box','box_waves'],"Print the box right way up","Floor on the bed. 4 walls, 20% infill, no supports."),
  mk(['nose_end','nose_waves','tail_end','tail_waves','door','door_letters'],"Print the ends and the door flat","Ends with the waves on the bed. Door with its inside face on the bed, letters up. No supports."),
  mk(['turf_lid','bowl','shelf','food_box','food_box_back','dinner_bed','dinner_crust','dinner_pepperoni'],"Print the lid, bowl, shelf and food","Lid grass side up. Shelf upside down. Food box halves flat. No supports."),
  mk(['reader_holder','hub','lock','lock_tongue'],"Print the small pieces","Hub and lock pieces solid, 100% infill. Reader holder upside down with small supports.")],
 "flexible":["box_waves","round_board","usb_socket","reader","window","hub","servo","screws_paws","screw_lock","lock_tongue","door","door_letters"]+body+head,
 "steps":[{"title":"Put the reader in its holder","note":"Do all of this with no children in the room.\nPower off. Plug the reader's cable in first, then drop the reader in with its face up and do up its nut from below.","moves":[{"add":"reader","on":"reader_holder","from":"+z"}]},
  {"title":"Slide the reader in","note":"From the nose end, under the two rails.\nLead its cable through the covered duct behind the cabinet to the board end.","moves":[{"add":"box","on":"reader_holder","from":"+y"},{"add":"box_waves","on":"box","from":"+x"}]},
  {"title":"Pour the weights","note":"Fill the two pockets beside the reader with concrete, to 1/4 inch (5 mm) below the top.\nLet it set for a day.","show":["box"]},
  {"title":"Set in the board","note":"The round board lies on its side in the cradle, speaker to the tail end.\nPack it with foam. Screw the USB-C socket in from inside the back wall.","moves":[{"add":"usb_socket","on":"box","from":"+z"},{"add":"round_board","on":"box","from":"+z"}]},
  {"title":"Screw on the two ends","note":"The end with the round of holes goes over the speaker.","moves":[{"add":["nose_end","nose_waves"],"on":"box","from":"-y"},{"add":["tail_end","tail_waves"],"on":"box","from":"+y"},{"add":"screws_ends","on":"box","from":"-y","by":"screw"}]},
  {"title":"Shelf and door","note":"Set the shelf on its rails. Drop the door's lower pin into the hole in the box floor.","moves":[{"add":"shelf","on":"box","from":"+z"},{"add":["door","door_letters"],"on":"box","from":"+z"}]},
  {"title":"Put on the coin lock","note":"Knob through the door from outside, tongue on its square from inside, then the washer and screw.\nThe tongue should turn behind the door frame.","moves":[{"add":"lock","on":"door","from":"+x"},{"add":"lock_tongue","on":"door","from":"-x"},{"add":"screw_lock","on":"lock_tongue","from":"-x","by":"screw"}]},
  {"title":"Put the servo in his neck","note":"Feed the lead down through the back leg first, until the plug comes out under the paw.\nSlide the servo in and drive its own two screws.\nCenter the servo with its board before the next step.","moves":[{"add":["body_tan","body_brown","body_copper"],"on":"body_black","from":"+z"},{"add":"servo","on":"body_black","from":n}]},
  {"title":"Hub, then head","note":"Press the hub on the cross horn and drive the servo's center screw.\nPush his head on until it clicks, looking a little to his left as he does in the model.\nDrive the lock screw in at the back of his neck.","moves":[{"add":"hub","on":"servo","from":n},{"add":head,"on":"hub","from":n},{"add":"screw_neck","on":"head_black","from":"+y","by":"screw"}]},
  {"title":"Window and bowl","note":"Lay the clear disc in its seat in the lid. Set the bowl over it and drive three screws from below.","moves":[{"add":"turf_lid","on":"body_black","from":"-z"},{"add":"window","on":"turf_lid","from":"+z"},{"add":"bowl","on":"turf_lid","from":"+z"},{"add":"screws_bowl","on":"turf_lid","from":"-z","by":"screw"}]},
  {"title":"Stand him on the lid","note":"His lead goes through the hole under the back paw.\nTwo longer screws for the front paws, two shorter for the back, from below.","moves":[{"add":"screws_paws","on":"turf_lid","from":"-z","by":"screw"}]},
  {"title":"Plug in and close","note":"Power off. Plug in the servo, the reader and the USB-C cable. Which pins the round board has free is not confirmed yet.\nSet the lid on, guiding the door's top pin into its hole, and drive the eight screws.","moves":[{"add":"box","on":"turf_lid","from":"-z"},{"add":"screws_lid","on":"turf_lid","from":"+z","by":"screw"}]},
  {"title":"Fill the cabinet","note":"Put the dinner in its box, stand the box on the shelf with its label to the door, close the door and turn the coin lock.\nMini foods and toys are a choking hazard for small children. Keep the lock turned.","moves":[{"add":["dinner_bed","dinner_crust","dinner_pepperoni"],"on":"bowl","from":"+z"},{"add":["food_box","food_box_back"],"on":"shelf","from":"+x"}]}]}
S=b["steps"]
S[1]["moves"]=[{"add":["box","box_waves"],"on":"reader_holder","from":"+y"}]
S[7]["moves"]=[{"add":body[1:],"on":"body_black","from":"+z"},{"add":"servo","on":"body_black","from":n}]
S[9]["moves"]=[{"add":"window","on":"turf_lid","from":"+z"},{"add":"bowl","on":"turf_lid","from":"+z"},{"add":"screws_bowl","on":"turf_lid","from":"-z","by":"screw"}]
S[10]["moves"]=[{"add":"body_black","on":"turf_lid","from":"+z"},{"add":"screws_paws","on":"turf_lid","from":"-z","by":"screw"}]
S[11]["moves"]=[{"add":"turf_lid","on":"box","from":"+z"},{"add":"screws_lid","on":"turf_lid","from":"+z","by":"screw"}]
S[12]["moves"]=[{"add":["dinner_bed","dinner_crust","dinner_pepperoni"],"on":"bowl","from":"+z"},{"add":"food_box_back","on":"shelf","from":"+x"},{"add":"food_box","on":"food_box_back","from":"+x"}]
json.dump(t,open(P+'/try_it.tab.txt','w'),indent=1); json.dump(b,open(P+'/build_it.tab.txt','w'),indent=1)
