"""Who the people of each interior are and what of theirs is seen: what furnishing.py asks about a home, a shop or a hall.

LIFE: cell -> (what is different about this one, who holds it in the rows' words, seats at the table, [touches]). A touch is one thing that
belongs to these people and no other: (room, piece, where, why). Where: wall (hung), floor (at a wall), hearth, bed, corner, or over:<role>.
"""
SAX, DUN, MIX = 'Saxhleel', 'Dunmer', 'Saxhleel and Dunmer'
B, CR, TJ, WJ, LB, WB = 'store barrel', 'crate', 'tall jar', 'wide jar', 'lidded basket', 'wide basket'
EAR, MIR, BAS, CHI, LAN = 'drying elves ear', 'drying frost mirriam', 'hanging basket', 'wind chimes', 'hanging lantern'
STAR, FLAT, PANEL, FEA, WASH, RUG, SCR, BCH = 'woven star', 'flat basket', 'woven panel', 'feather hanging', 'washstand', 'rush rug', 'scroll chest', 'back bench'

LIFE = {
 'Canal01': ('A wheelwright whose shop is the front room. Wheels go out by the wagon yard; the family eats behind the smell of tar.', 'the wheelwright\'s household', 3, [('1.0', WB, 'floor', 'shavings, kept to light the oven'), ('0.0', CHI, 'over:table', 'cut from old spokes'), ('1.1', STAR, 'wall', 'the lodger\'s own, from home')]),
 'Canal01Return1': ('Three small homes joined along one walk. They share water, wood and children, so every door has a neighbour\'s basket by it.', 'the three households', 4, [('0.0', WB, 'floor', 'a neighbour\'s, to be given back'), ('1.0', WASH, 'floor', 'one bowl for three homes'), ('1.1b', FEA, 'wall', 'the elder is listened to along the whole walk')]),
 'Canal02': ('A scribe who writes letters for people who cannot. Whoever waits sits at the wall and hears other people\'s business.', 'the scribe\'s household', 3, [('0.0', BCH, 'floor', 'people wait their turn for a letter'), ('0.1b', SCR, 'bed', 'forty years of other people\'s letters'), ('0.1', RUG, 'bed', 'the lodger brought it')]),
 'Canal02Return1': ('A lamp trimmer who tends the lane\'s lamps at dusk and sleeps late. A mixed family: a reed star over the oven, an ash jar on the shelf.', 'the lamp trimmer\'s household', 4, [('0.0', STAR, 'wall', 'made by the Saxhleel side of the family'), ('1.0b', TJ, 'corner', 'oil for the lane\'s own lamps'), ('1.1', WJ, 'bed', 'warm water for old hands')]),
 'Canal03': ('A meal sifter in a tall narrow house. Flour gets up every stair, so food is kept in jars with lids.', 'the sifter\'s household', 4, [('0.1', LB, 'floor', 'meal sold by the basket'), ('1.0', BAS, 'over:table', 'bread, out of reach of mice'), ('2.0', FLAT, 'wall', 'the winnowing tray')]),
 'Canal03Return1': ('Salt packers. Salt draws the damp, so nothing cloth hangs near the work and the beds are upstairs.', 'the packers\' household', 4, [('0.0', WJ, 'corner', 'the household\'s own salt'), ('0.1b', PANEL, 'wall', 'woven by the elder as a girl'), ('1.0', WB, 'floor', 'broken jars, sold for grit')]),
 'Canal04': ('Two old store rooms of a field-owning family. The seed rice is here, and the one person trusted to count it.', 'a field-owning family', 2, [('0.0', LB, 'floor', 'this year\'s seed rice'), ('0.1', TJ, 'corner', 'oil against weevils')]),
 'Canal04.1': ('Field-owners who dip their own candles, because the grandmother did. Good things are few and all of them old.', 'a field-owning family', 5, [('1.0', PANEL, 'wall', 'the family\'s fields, as the weaver saw them'), ('1.1', SCR, 'bed', 'the claim to the north paddy'), ('1.2', RUG, 'bed', 'the child\'s side of the room')]),
 'Canal04Return1': ('One laundry worker\'s room, with the tubs by the door and the bed behind.', 'the laundry worker', 1, [('0.0', WASH, 'floor', 'clean water never runs short here')]),
 'Canal04Return1.1': ('The laundry\'s overseer and family, with an apprentice above the kettle.', 'the laundry household', 4, [('1.0', LB, 'floor', 'the palace\'s linen, kept apart'), ('1.2', STAR, 'wall', 'the apprentice\'s mother sent it'), ('1.2b', FLAT, 'wall', 'a wedding tray')]),
 'Canal04Return1.2': ('A family of three in one room behind the screen. The tub is also the child\'s bath.', 'the family behind the screen', 3, [('2.0', BAS, 'over:table', 'the food is kept from the damp'), ('2.0', FLAT, 'wall', 'a tray that is never used')]),
 'Canal04Return1.3': ('An old laundry hand\'s room: a bed, a chest and her reeds.', 'an old laundry hand', 1, [('3.0', STAR, 'wall', 'she makes one each winter'), ('3.0', WB, 'floor', 'reeds for the next')]),
 'Canal05': ('An eel trap maker by the lower pass. Everything smells of the canal, and dinner is eel.', 'the trap maker\'s household', 2, [('0.0', WJ, 'hearth', 'eel fat for the lamps'), ('0.0', MIR, 'over:table', 'for the eel'), ('1.0', LB, 'bed', 'the apprentice owns this much')]),
 'Canal05Return1': ('A mat weaver whose own floor is bare: every mat is sold.', 'the mat weaver\'s household', 3, [('0.0', PANEL, 'wall', 'the one piece that is not for sale'), ('1.0', TJ, 'corner', 'water to keep the rush soft')]),
 'Canal06': ('Sail stitchers in a tall house. Three generations, a floor each, and the lodger pays for the canvas.', 'the stitchers\' household', 4, [('1.0', FLAT, 'wall', 'for the fish on feast days'), ('1.1b', FEA, 'wall', 'the elder once steered a chief\'s boat'), ('0.1', SCR, 'bed', 'sail plans'), ('1.2', CHI, 'over:berth', 'tells her when the wind turns')]),
 'Canal07': ('Watch families. The locksmith is a watchman off duty, and no lock in the lane is a secret here.', 'the watch families', 4, [('0.0', BCH, 'floor', 'boots come off here'), ('1.1', LB, 'bed', 'the lodger\'s kit, packed')]),
 'Canal08': ('Dunmer spice grinders over the market. The shop is all jars and the home upstairs smells of it. Old manners: nobody eats before the shrine is lit.', 'the spice grinders', 3, [('0.0', TJ, 'corner', 'pepper by the jar, for the ships'), ('0.0', EAR, 'over:counter', 'sold by the bunch'), ('0.1', SCR, 'floor', 'the family\'s papers from Tear'), ('0.1', WASH, 'floor', 'hands are washed before the shrine')]),
 'Canal08Return1': ('Dyers. Their hands are blue to the wrist, and so is the door. Cloth comes in white and leaves the colour the buyer can pay for.', 'the dyers', 4, [('0.0', BCH, 'floor', 'whoever brings cloth waits while it is weighed'), ('0.1', STAR, 'wall', 'every colour they can make, one spoke each'), ('0.1b', RUG, 'bed', 'dyed with what was left over')]),
 'Canal09': ('A wood carver who lives with the work. The good panel is on the wall and the bad one is in the oven.', 'the wood carver\'s household', 2, [('0.0', FLAT, 'wall', 'a pattern to copy'), ('1.0', LB, 'hearth', 'chips for the fire')]),
 'Canal10': ('A cobbler\'s house one room wide. The stair is the hall, and everything hangs.', 'the cobbler\'s household', 3, [('1.0', BAS, 'over:table', 'there is no floor to spare'), ('1.2', WJ, 'bed', 'the elder will not come down for water'), ('0.0', FLAT, 'wall', 'the only bare wall in the house')]),
 'Canal11': ('A Dunmer couple who roll incense for the shrine court. They keep the ancestor shelf better than the roof.', 'the incense rollers', 3, [('0.0', SCR, 'bed', 'prayers for the dead, copied fair'), ('0.0', WASH, 'floor', 'resin is hard to get off')]),
 'Canal11.1': ('The son of the incense rollers and family, above them and not on speaking terms: a separate fire and a separate shrine.', 'the younger incense rollers', 3, [('1.0', TJ, 'corner', 'their own resin, bought elsewhere')]),
 'Canal12': ('A field-owning family with a Vicecanon in it. People come to ask favours, so there is a seat by the door and nothing on the table to read.', 'a field-owning family', 5, [('0.0', FEA, 'wall', 'the Vicecanon\'s, from the first hearing'), ('0.0', BCH, 'floor', 'for whoever has come to ask'), ('0.0', SCR, 'bed', 'field claims, locked in the mind of one person')]),
 'Canal12.1': ('The younger branch of the same field-owning family. They carve stone in the dry months and are proud of it.', 'the younger field-owners', 4, [('1.0', PANEL, 'wall', 'a wedding gift from the lower paddies'), ('1.0', LB, 'floor', 'seed kept back from the last harvest')]),
 'Canal13': ('A couple who string beads for the quay stalls. Small house, small work, good eyes.', 'the bead stringers', 2, [('0.0', CHI, 'over:table', 'strung from beads that split'), ('0.0', STAR, 'wall', 'shell and rush')]),
 'Canal13.1': ('A widow and her sister over the bead stringers, who buy the shell and drill it.', 'the shell drillers', 2, [('1.0', FLAT, 'wall', 'for sorting shell'), ('1.0', WJ, 'corner', 'sand and water for drilling')]),
 'Canal14': ('The gang foreman\'s house. Nine people eat here in harvest and two sleep here. The pot is never small.', 'the foreman\'s household', 6, [('1.0', FEA, 'wall', 'given by the gang after the flood year'), ('0.0', TJ, 'corner', 'the gang\'s drinking water'), ('1.0', FLAT, 'wall', 'rice is served from it'), ('0.0b', LB, 'floor', 'rice taken as wages')]),
 'Canal15': ('A fisher\'s family at the reed end. The nets have the best room.', 'the fisher\'s household', 3, [('0.0', EAR, 'over:open hearth', 'smoked with the fish'), ('0.0', FLAT, 'wall', 'the catch is shared out on it'), ('1.0', LB, 'bed', 'floats the children carve')]),
 'Canal16': ('Three hands of the saltrice gang who share a house because it is near the gate. Nobody has much and nobody locks anything.', 'the gang hands', 3, [('0.0', WB, 'floor', 'three pairs of wading sandals'), ('0.0', STAR, 'wall', 'one of them has a daughter up river'), ('1.0', B, 'floor', 'rice beer, bought together')]),
 'Canal16Stilt': ('An eel catcher and a child on stilts over the water. The floor hatch is the larder.', 'the eel catcher', 2, [('0.0', BAS, 'over:open hearth', 'line and hooks, out of the child\'s reach')]),
 'Canal17': ('Gang hands who dry cloth in the lane between harvests. The long room is half theirs and half the washing\'s.', 'the gang hands', 4, [('0.0', PANEL, 'wall', 'left by the family who had the house before'), ('0.0', WB, 'floor', 'pegs')]),
 'Canal17Stilt': ('A weaver alone with a loom that fills the house. The bed is where the loom is not.', 'the stilt-house weaver', 1, [('0.0', STAR, 'wall', 'a first piece, kept to laugh at')]),
 'Canal18': ('Four small reed homes at the dock steps, all cousins. Which child belongs where is settled at supper.', 'the cousins at the dock steps', 4, [('0.0', WB, 'floor', 'driftwood and rope'), ('2.0', CHI, 'over:table', 'the oldest cousin cannot sleep without it'), ('3.0', FLAT, 'wall', 'everyone\'s serving tray'), ('1.0', TJ, 'corner', 'water carried up once a day')]),
 'Canal18Stilt': ('An old couple who have been here longer than the bridge. Two beds, one fire, and two seats that face each other.', 'the old couple', 2, [('0.0', FEA, 'wall', 'they are asked about old boundaries'), ('0.0', WJ, 'floor', 'her medicine')]),
 'Canal19': ('A Dunmer tile painter\'s family beside the blue arcade that the grandfather glazed.', 'the tile painter\'s household', 3, [('0.0', SCR, 'bed', 'patterns pricked on paper'), ('0.0', TJ, 'corner', 'glaze, bought by the jar')]),
 'Canal19.1': ('The tile painter\'s sister, who draws the patterns and never touches the kiln.', 'the pattern drawer', 2, [('1.0', SCR, 'floor', 'every pattern in the arcade'), ('1.0', WASH, 'floor', 'clean hands for clean paper')]),
 'Canal20': ('A hide scraper and an old mother. The work is kept by the door because of the smell, and she sleeps upstairs with the window open.', 'the hide scraper\'s household', 2, [('1.0', MIR, 'over:hearth', 'against the smell'), ('1.1', STAR, 'wall', 'her mother\'s'), ('0.0', WASH, 'floor', 'used often')]),
 'Canal21': ('An old Dunmer woman who sells herbs and prays for a stolen mask. The place where it hung is kept bare.', 'the old woman of the shrine court', 2, [('0.0', SCR, 'bed', 'letters about the mask, none answered'), ('1.0', EAR, 'over:table', 'what she did not sell')]),
 'Canal22': ('One Dunmer clerk\'s room at the hearing recess: a bed, a chest and clean cuffs.', 'the hearing clerk', 1, [('0.0', WASH, 'floor', 'the clerk is never seen unwashed')]),
 'Canal22.1': ('A Dunmer widow who lets nobody in and sees everything that happens at the hearings.', 'the widow over the recess', 2, [('1.0', SCR, 'bed', 'she writes down who came and when')]),
 'Canal23': ('Two divers, and a child who can already hold a breath longer than either.', 'the divers\' household', 3, [('1.0', CR, 'floor', 'what the last wreck gave up'), ('0.1', WB, 'floor', 'weights and line'), ('0.0', CHI, 'over:table', 'made from ship\'s glass'), ('0.2', FEA, 'wall', 'for a brother who did not come up')]),
 'Canal23Stilt': ('A cutpurse who passes for a ferry hand. Everything here can be carried out of the hatch in one go.', 'the ferry hand', 2, [('0.0', LB, 'bed', 'more small purses than one person needs')]),
 'Canal24': ('The ferryman has the upper room and the dock family has the rest. The ferryman is never in it, so the children play there.', 'the dock family', 4, [('0.1', SCR, 'bed', "charts of where a father's boat may lie"), ('0.0', FLAT, 'wall', 'fish go to the neighbours on it'), ('0.0b', TJ, 'corner', 'brine')]),
 'Canal24Return1': ('Basket makers on the quay. They sell from the doorstep, and what is on the wall is the price list.', 'the basket makers', 4, [('0.0', FLAT, 'wall', 'one of each size they make'), ('0.0', FLAT, 'wall', 'the next size'), ('0.1b', BAS, 'over:berth', 'the smallest child\'s cradle toy')]),
 'Canal25': ('A Dunmer dealer in old Velothi things. The shop shows little and says there is more; the good pieces are upstairs.', 'the dealer in old things', 3, [('0.0', SCR, 'floor', 'papers that say where each piece came from'), ('0.0', CR, 'floor', 'packed in straw, address scratched out'), ('0.1b', SCR, 'bed', 'the papers that are true')]),
 'Canal25Return1': ('A pot mender with small children, so mended pots stand high and unmended ones low.', 'the pot mender\'s household', 4, [('0.0', TJ, 'corner', 'riveted twice and still in use'), ('0.0b', RUG, 'bed', 'the small child sleeps through anything on it')]),
 'Canal25Return2': ('A tutor who teaches letters to field children before work.', 'the tutor\'s household', 4, [('0.0', BCH, 'floor', 'pupils sit in a row'), ('0.0', STAR, 'wall', 'the children made it badly and gave it')]),
 'Canal25Return2.1': ('A second tutor, for the field-owners\' children, who pay and are never on time.', 'the upper tutor\'s household', 3, [('1.0', SCR, 'floor', 'books lent by the reading room'), ('1.0', FEA, 'wall', 'a gift from a grateful house')]),
 'Canal26': ('A weaver\'s house with seven sleepers: family, elder, apprentice, lodger. The loom downstairs never stops while there is light.', 'the weaver\'s household', 6, [('0.0', PANEL, 'wall', 'the piece that made the house\'s name'), ('0.1', WJ, 'bed', 'the elder\'s water'), ('0.2b', RUG, 'bed', 'woven on the small loom'), ('0.1b', LB, 'floor', 'spun this week'), ('0.2c', STAR, 'wall', 'bought from the mistress of the house')]),
 'Canal26.1': ('The apprentice\'s loom and bed, one room away from being told off.', 'the apprentice weaver', 1, [('1.0', STAR, 'wall', 'practice')]),
 'Canal27': ('A couple who came in from the paddies with what fitted on one cart.', 'the couple from the paddies', 3, [('0.0', FLAT, 'wall', 'it still has rice in the weave'), ('0.0', TJ, 'corner', 'their own well\'s water, the last of it')]),
 'Canal27.1': ('A porter\'s family above. They are saving for a boat and the money is in the oil jar.', 'the porter\'s household', 3, [('1.0', TJ, 'corner', 'nobody remarks on how heavy it is'), ('1.0', CHI, 'over:table', 'the sound of the boat they will have')]),
 'Canal28': ('A boat builder\'s family. The beds are built like bunks and the children sleep best when it rains.', 'the boat builder\'s household', 5, [('1.0', BAS, 'over:table', 'a net bag for fruit, as on a boat'), ('0.0', TJ, 'corner', 'pitch oil'), ('1.1b', CHI, 'over:berth', 'off the first boat they sold'), ('0.1', LB, 'bed', 'her own tools')]),
 'Cardruhn': ('Ervyn Cardruhn\'s household: a trading house that is smaller than its name. Good chest, good shrine, plain food.', 'House Cardruhn', 3, [('0.0', SCR, 'bed', 'letters from kin who sold up'), ('0.0', WASH, 'floor', 'the good bowl')]),
 'Cardruhn.1': ('The shipping desk. Everything the house still owns passes over it.', 'House Cardruhn', 1, [('1.0', CR, 'floor', 'the next crate for Tear'), ('1.0', BCH, 'floor', 'ship\'s masters wait here')]),
 'ConclaveOne': ('One enchanter under a small dome. The counter is for people who buy scrolls; the table is for people who know what they are doing.', 'the enchanter', 1, [('0.0', SCR, 'floor', 'scrolls that are not for sale'), ('0.0', WASH, 'bed', 'nothing is touched with dirty hands')]),
 'DockTavern': ('Dock hands in front, quieter people at the back. Anyone may use the hearth pot if they put something in it.', 'the innkeeper', 4, [('1.0', B, 'floor', 'the cask that is open'), ('0.0', B, 'floor', 'the cask for tomorrow'), ('1.0', LAN, 'over:table', 'faces are seen at this table'), ('0.0', EAR, 'over:hearth', 'for the pot'), ('1.1', WASH, 'floor', 'the guest\'s bowl'), ('0.0', BCH, 'floor', 'whoever has no table')]),
 'GuildGranary': ('Saltrice in a hall that was built for mages. The tally clerk works alone and likes it.', 'the grain factors', 1, [('0.0', LB, 'floor', 'the sample of each load'), ('2.0', WB, 'floor', 'sweepings, given to whoever asks')]),
 'HideStore': ('Hides below, and above them a person who buys what fell off a boat. The smell keeps the watch out.', 'the hide factor', 1, [('0.0', BCH, 'floor', 'trappers wait to be paid'), ('0.1', CR, 'bed', 'it came in last night and leaves tonight'), ('0.1', LAN, 'over:desk', 'the work is done after dark')]),
 'MerchantHall': ('Brokers\' hall: deals made at the tables, money counted upstairs. Whoever has nothing to sell sits by the fire and listens.', 'the brokers', 4, [('0.0', SCR, 'floor', 'this month\'s prices'), ('0.1', SCR, 'floor', 'contracts'), ('0.0', LB, 'floor', 'rice from three landings, to compare'), ('0.1', PANEL, 'wall', 'bought dear so that buyers see it')]),
 'MothArms': ('The fort quartermaster sells what the fort does not need. Everything has a number and a place.', 'the quartermaster', 1, [('0.0', CR, 'floor', 'arrows by the hundred'), ('1.0', B, 'floor', 'oil for the blades'), ('1.1', SCR, 'bed', 'the issue book, ten years back')]),
 'MothBarracks': ('Eight watch bunks and one bed for a stranger. The Archwardens keep Imperial hours and Argonian food.', 'the garrison', 4, [('0.0', STAR, 'wall', 'homesick, all of them'), ('1.0', WASH, 'floor', 'inspected every morning'), ('0.1', BCH, 'floor', 'boots on, boots off'), ('1.0', BAS, 'over:mess table', 'onions, out of the damp')]),
 'MothBond': ('The lock-up. Two cells, a gaoler who cooks for them, and a store of what was taken.', 'the gaoler', 2, [('0.0', BCH, 'floor', 'for whoever has come to pay'), ('0.1', SCR, 'floor', 'who was held and why'), ('1.0', MIR, 'over:table', 'prison food needs it')]),
 'MothCaptain': ('The captain\'s quarters: an old land-managing family\'s child who files everything and sleeps badly.', 'the captain', 2, [('0.0', SCR, 'floor', 'orders from the Archwardens'), ('1.1', WASH, 'floor', 'up before the garrison'), ('1.0', PANEL, 'wall', 'the family\'s, from before the fort')]),
 'Nine': ('A chapel for a faith with one priest and four pews left. It is swept every day.', 'the chapel', 1, [('0.0', WJ, 'corner', 'lamp oil, rationed')]),
 'Nine.1': ('The last priest of the Nine in Thorn, who cooks for two out of habit.', 'the priest of the Nine', 2, [('1.0', SCR, 'bed', 'births, marriages, and mostly deaths'), ('1.0', BCH, 'floor', 'where the other priest sat')]),
 'NineReturn1': ('Chapel lodgings, first house: a long table where lodgers eat what the priest can afford.', 'the lodgers', 3, [('0.0', BCH, 'floor', 'newcomers sit here first')]),
 'NineReturn1.1': ('Chapel lodgings, the upper rooms: five people with one shelf each.', 'the lodgers', 4, [('1.0', STAR, 'wall', 'left by a lodger who paid that way'), ('1.1c', WJ, 'bed', 'the elder pays in advice'), ('2.1', LB, 'bed', 'everything the apprentice owns'), ('1.0b', TJ, 'corner', 'water for all of them')]),
 'OldKeep': ('The watch house. Bounties are paid at the counter, and the money goes in one chest and most of it comes out again.', 'the watch', 4, [('0.0', BCH, 'floor', 'people who have come to complain'), ('0.2', WASH, 'floor', 'the sergeant\'s'), ('1.0', B, 'floor', 'lamp oil for the rounds'), ('0.1', SCR, 'floor', 'cases nobody asks about')]),
 'OldKeepReturn1': ('The watch\'s barracks. Two peoples share the bunks and only the cooking is argued about.', 'the watch', 6, [('0.0', TJ, 'corner', 'fermented fish, to be kept shut'), ('0.0', MIR, 'over:hearth', 'the Dunmer cooks\' answer'), ('0.1b', STAR, 'wall', 'over the Saxhleel end'), ('1.0', B, 'floor', 'sand and rags for the blades')]),
 'OldKeepReturn1.1': ('The corporals\' floor of the barracks, with a table for cards.', 'the watch', 4, [('2.0', B, 'floor', 'beer, against the rules'), ('2.2', SCR, 'bed', 'the duty list')]),
 'ResinShop': ('A Dunmer apothecary who sells marsh resin to people who grew up on it, and is careful to be exact.', 'the resin seller', 2, [('1.0', EAR, 'over:counter', 'sold by the bunch'), ('1.0', WJ, 'corner', 'resin in the rough'), ('2.0', TJ, 'corner', 'a year\'s oil'), ('1.1b', WASH, 'floor', 'resin sticks'), ('2.1', SCR, 'floor', 'recipes, with corrections')]),
 'ResinShopReturn1': ('The drying loft: resin sorted by colour near the window and stored by age away from it.', 'the resin seller', 1, [('1.0', EAR, 'over:sorting table', 'dries here first'), ('0.0', TJ, 'corner', 'dark resin, five years old')]),
 'Riana': ('A reading room. The books are lent on trust and most come back.', 'the keeper of the books', 2, [('0.0', SCR, 'floor', 'books too old to lend'), ('0.0', RUG, 'floor', 'children read lying down')]),
 'Riana.1': ('A hall let by the evening, with its keeper asleep behind it.', 'the keeper of the books', 6, [('1.0', FLAT, 'wall', 'for feasts'), ('1.0', LAN, 'over:reading table', 'most meetings are after dark')]),
 'SaintRoris': ('The shrine. The Dunmer built it; both peoples kneel in it.', 'the Temple', 0, [('0.0', TJ, 'corner', 'oil for the pans')]),
 'SaintRorisReturn1': ('The priests\' house. The healer\'s room is the busiest room in it.', 'the Temple', 6, [('0.0', WJ, 'hearth', 'gruel for the sick'), ('0.0c', EAR, 'over:healer\'s table', 'dried by the healer'), ('0.0b', SCR, 'floor', 'the saint\'s day book'), ('0.0d', WASH, 'floor', 'one for all eight')]),
 'SaltriceQueen': ('A trading ship at rest. Everything that can move is wedged, tied or in a chest.', 'the ship', 3, [('0.0b', WB, 'floor', 'someone\'s knitting'), ('0.1', SCR, 'bed', 'old charts'), ('0.1', LAN, 'over:desk', 'the log is written at night')]),
 'StoneMarket': ('A hall of the old city used as a weigh house. The balance is older than the market and nobody has caught it lying.', 'the weigh house', 1, [('0.0', WB, 'floor', 'weights that failed the test'), ('0.0', LB, 'floor', 'the town\'s tenth')]),
 'TearFactors': ('A common room for traders from Tear, with a keeper who hears every price first.', 'the keeper of the lodging', 2, [('0.0', BCH, 'floor', 'factors talk here'), ('0.0', B, 'floor', 'a cask the last guest did not finish')]),
 'TearFactors.1': ('A room let whole to two factors of Tear, who trust each other as far as the two chests.', 'the factors of Tear', 2, [('1.0', SCR, 'floor', 'contracts, tied and sealed'), ('1.0', WASH, 'floor', 'the lodging is known for it')]),
 'ThornPalace': ('A Dunmer lord\'s palace that a town council has moved into. The benches are moved to where people can hear, and nobody sits higher than anybody.', 'the house of the Vicecanons', 8, [('0.0', FEA, 'wall', 'the Vicecanons are elders first'), ('0.0', SCR, 'floor', 'petitions not yet read'), ('0.1', PANEL, 'wall', 'the paddies at harvest, a gift of the gangs'), ('0.2b', SCR, 'floor', 'claims since the freeing'), ('0.2', STAR, 'wall', 'from home'), ('0.2c', WASH, 'floor', 'for guests'), ('0.2d', SCR, 'floor', 'the steward\'s accounts')]),
 'TollClerk': ('An Imperial clerk\'s office with the clerk\'s own rooms behind it. Three copies of everything.', 'the toll clerk\'s household', 3, [('1.0', SCR, 'floor', 'last year\'s tolls'), ('0.0', WASH, 'floor', 'ink'), ('0.1', RUG, 'bed', 'cold stone, old feet')]),
 'TollClerkReturn1': ('The copyists\' room. Quiet, warm, and nobody has looked at the oldest shelf in years.', 'the toll clerk', 1, [('0.0', SCR, 'floor', 'to be copied'), ('1.0', CR, 'floor', 'blank paper from Gideon')]),
 'TwoLanterns': ('Llaros Seloth mends rope and lives quietly. There is always one more bed made up than there are people to sleep in it.', 'Llaros Seloth', 4, [('0.0', WB, 'floor', 'rope to be fetched'), ('0.1', WASH, 'floor', 'a guest can wash'), ('0.2', SCR, 'bed', 'the rope trade\'s accounts'), ('1.1', RUG, 'bed', 'warm floor'), ('1.0b', TJ, 'corner', 'cooking oil')]),
 'TwoLanternsReturn1': ('The back house: a large plain household that keeps to itself.', 'the back household', 5, [('0.0', LB, 'floor', 'mending'), ('1.2b', SCR, 'bed', 'the children\'s schooling'), ('2.0', EAR, 'over:table', 'for coughs'), ('1.1', WJ, 'bed', 'the elder\'s')]),
 'Ulvarys': ('A counting-house on top of a warehouse. The factor can see the whole floor from the desk, except one corner.', 'the Ulvarys factor', 2, [('0.0', SCR, 'floor', 'bills of lading'), ('0.1', SCR, 'floor', 'ledgers closed and tied'), ('2.0', B, 'floor', 'the watchmen\'s beer, allowed'), ('1.0', LAN, 'over:receiving counter', 'boats are unloaded before dawn')]),
 'Vicecanons': ('The evidence room and the clerk of the log. What was stolen stays here until somebody proves it is theirs.', 'the Vicecanons\' clerk', 1, [('0.0', BCH, 'floor', 'owners wait to be believed'), ('0.0', SCR, 'floor', 'the log of land and water')]),
 'Vicecanons.1': ('The hearing room. Two benches, equal in height, and the factor between them.', 'the Vicecanons', 1, [('1.0', FEA, 'wall', 'the law here is the elders\' law'), ('1.0', SCR, 'floor', 'judgements to be read back')]),
 'Votives': ('One seller of oil and offerings who sleeps behind the shelves. The stock is mostly for people who are sorry.', 'the seller of offerings', 1, [('0.0', TJ, 'corner', 'temple oil'), ('0.0', WASH, 'bed', 'oil gets everywhere')]),
 'WestForge': ('A Saxhleel smith who bought an Imperial forge. The upper rooms are cool and bare, because the lower one is not.', 'the smith', 2, [('0.0', CR, 'floor', 'hinges to be fetched'), ('0.1', WJ, 'corner', 'cold water'), ('0.2', STAR, 'wall', 'the only soft thing in the house'), ('1.0', LB, 'floor', 'rags')]),
}


class House:
    def __init__(self, rec):
        k = rec['shell']; self.about, self.folk, self.n, self.touch = LIFE[k]; self.s = sum(map(ord, k)); self.lives = L = rec['built']['lives']; self.sax = 'Saxhleel' in L; self.dun = 'Dunmer' in L; self.k = k
        self.key = self.folk; self.trade = None; self.rug = self.sax and self.s % 3 != 0; self.bare = set(); self.cold = {'0.2', '0.2b', '0.2c', '0.2d', '0.0d'} if k in ('ThornPalace', 'SaintRorisReturn1') else set(); self.i = 0
        self.table = ['where the household eats', 'supper, and the day\'s work before supper', 'near the fire, where it is warm to eat', 'the one table, used for everything'][self.s % 4]
        self.meal = ['bowls for the next meal', 'fish, rice and a jug', 'what was left at noon', 'fruit and flat bread'][self.s//2 % 4]; self.pot = ['rice and whatever came out of the canal', 'a pot that is never quite empty', 'the evening meal', 'broth, kept warm for whoever is late'][self.s//3 % 4]; self.cooks = ['fish is cleaned here', 'dough and greens', 'whoever cooks stands with the light behind'][self.s % 3]

    def turn(self, xs): self.i += 1; return xs[(self.s+self.i) % len(xs)]
    def bed(self, q, p): return self.turn(['away from the door', 'against the wall that keeps the day\'s warmth', 'where the noise of the lane is least', 'close enough to hear the others', 'the morning light does not reach it']) if 'sick' not in (q.get('note') or '') else 'a sickbed, reached from the side'
    def at_table(self, p): return max(1, min(self.n, 4))
    def long(self, q): return 'sewn' if self.s % 2 else 'nesw'
    def wood(self, q): return ('left', 'right') if self.s % 2 else ('right', 'left')
    def amount(self, u): return {'for sale': 'full', 'papers': 'some', 'offerings': 'few'}.get(u) or ('few' if self.n < 3 else 'some')

    def store(self, p, q):
        """The household's own stores where the spot's note names nothing: food by the fire, else what they keep."""
        food = [[(B, 'rice'), (WJ, 'pickled greens'), (LB, 'dried fish')], [(TJ, 'cooking oil'), (B, 'smoked fish'), (WB, 'roots')], [(LB, 'saltrice'), (WJ, 'salt'), (B, 'rice beer')], [(B, 'water'), (LB, 'dried shrimp'), (TJ, 'palm oil')]]; dry = [[(CR, 'things not needed until the dry season'), (LB, 'spare bedding'), (WB, 'rope and sacking')], [(LB, 'winter cloth'), (CR, 'tools lent and brought back'), (TJ, 'lamp oil')], [(WB, 'baskets inside baskets'), (WJ, 'empty, being aired'), (CR, 'nobody has opened it since the move')], [(TJ, 'water'), (WB, 'firewood ends'), (LB, 'fishing gear')]]
        return self.turn(food if any(z['role'] in ('hearth', 'open hearth') for z in p.here) or not p.n.get('store') else dry)

    def stack(self, p, q):
        n = (q.get('note') or '')+q['role']; big = q['extent'][0] > 2.2
        if 'sack' in n: return [(LB, 'saltrice, sewn and tallied'), (WB, 'saltrice'), (LB, 'saltrice'), (WB, 'an open one, for the tally')]
        if 'hide' in n: return [(CR, 'hides, salted and folded'), (CR, 'hides for Tear'), (WB, 'offcuts'), (LB, 'tails and claws')]
        a = self.turn([[(CR, 'cloth'), (CR, 'cloth'), (LB, 'rice for the ships'), (WB, 'packing straw')], [(B, 'salt fish'), (B, 'salt fish'), (CR, 'pots in straw'), (LB, 'dye root')], [(CR, 'worked stone'), (TJ, 'lamp oil'), (CR, 'iron from up the coast'), (WB, 'rope')], [(B, 'resin, sealed'), (LB, 'saltrice'), (LB, 'saltrice'), (CR, 'tiles')]]); return a+(a[:2] if big else [])

    def counter(self, p, q):
        k = self.k; n = q.get('note') or 'things to be settled across the counter'
        if k in ('ThornPalace', 'TollClerk', 'OldKeep', 'Vicecanons.1', 'Cardruhn.1'): return 'papers', self.folk, 'some', n
        if k == 'DockTavern': return 'for sale', self.folk, 'full', 'jugs, cups and what there is to eat'
        return 'for sale', self.folk, 'some', n

    def shrine(self, q):
        if q['role'] == 'ancestor niche': return 'ash, a candle and something the dead liked'
        if q['role'] == 'household niche': return q.get('note') or 'a sprig from the Hist and small charms'
        return 'what visitors leave: candles, fruit, a coin'

    def hanging(self, p, q):
        """The room's one large bare wall. The Dunmer have no hanging of theirs in the table yet, so theirs is asked for and the wall left."""
        if self.sax: a = 'woven panel' if 'great field' not in (q.get('note') or '') else None
        else: a = None
        if a and not p.n.get('panel'): p.add('panel', a, 'dressing', [{'hung': q['id']+'-wall', 'along': s, 'height': h} for h in (1.6, 1.4) for s in ('middle', .1, .9)], 'the one large hanging of the house')
        elif a:
            for a in (.2, .8): p.add('tray', 'flat basket', 'dressing', [{'hung': q['id']+'-wall', 'along': b, 'height': 1.6+.12*(a > .5)} for b in (a, .5)], 'serving trays, hung where they dry')
        else: p.wants.append('a Dunmer wall hanging: the great field map' if 'great field' in (q.get('note') or '') else 'a Dunmer wall hanging'); p.leave(q['id'], q.get('note') or 'a hanging goes here')

    def pitch(self, p): return self.turn(['carved panels and stone beads', 'pots, stacked by size', 'lamps and lamp glass'])
    def pitched(self, p): return self.turn([(CR, CR), (LB, TJ), (WJ, WB)])


def of(rec): return House(rec)


def touches(p, r):
    """What of theirs is seen in this room, after what it is for."""
    here = {q['role']: q['id'] for q in reversed(p.here)}
    for k, piece, where, why in p.h.touch:
        if k != p.key: continue
        role = 'light' if piece == LAN else 'seat' if piece == BCH else 'container' if piece == B else 'dressing' if piece in (STAR, FLAT, PANEL, FEA, RUG, EAR, MIR, BAS, CHI) else 'store'
        f = dict(owner=p.folk, contents='food' if any(w in why for w in ('beer', 'cask', 'fish')) else 'stock', lock=0) if piece == B else dict(user='whoever waits') if piece == BCH else {}
        any_wall = p.cards(at=(.9, .1, .5, .3, .7))
        if where == 'wall': puts = [q for v in ((1.75, 2.) if piece != PANEL else (1.5, 1.35)) for q in p.cards('hung', (.5, .3, .7, .1, .9), height=v)]
        elif where == 'corner': puts = [{'corner': c, 'in': p.zone} for c in (('nw', 'se', 'ne', 'sw'), ('sw', 'ne', 'se', 'nw'))[p.h.s % 2]]+any_wall
        elif where == 'hearth': puts = [{'at': here[h], 'side': s, 'gap': .15, 'faces': 'same'} for h in ('hearth', 'open hearth') if h in here for s in ('left', 'right')]+any_wall
        elif where == 'bed' and p.sleepers: b = p.sleepers[0]['id']; puts = ([{'at': b, 'side': s, 'gap': .05} for s in ('front', 'left', 'right')] if piece == RUG else [{'at': b, 'side': s, 'gap': g, 'faces': 'same'} for g in (.05, .25) for s in ('left', 'right')])+(any_wall if piece != RUG else [])
        elif where.startswith('over:'): q = here.get(where[5:]) or here.get('table') or here.get('counter'); puts = [{'over': q or p.zone, 'where': w} for w in ([.5, .5], [.2, .5], [.8, .5], [.5, .2], [.5, .8])]
        elif piece == RUG: puts = [{'middle': p.zone, 'faces': s} for s in 'nesw']
        else: puts = any_wall
        p.add({'light': 'lantern', 'seat': 'wait', 'container': 'cask', 'dressing': 'own', 'store': 'kept'}[role], piece, role, puts, why, **f)
