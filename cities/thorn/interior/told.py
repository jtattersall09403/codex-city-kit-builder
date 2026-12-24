"""Whose room it is, told in things. The `why` of a goods row names what lies there (kits/core/furnish/words.json says which words are laid), so every
table, shelf and chest top of Thorn speaks of its own household: three or four plain things, the household's own first, never the same row twice.
It changes words only, never a place, so it runs over fitted rooms in a second:  python told.py"""
import json
import random
import re
import sys
from pathlib import Path

ROOMS = Path(__file__).resolve().parents[1]/'rooms'

# What this house has that no other has. Written house by house, from who lives there and what they do.
OWN = dict(
 Canal01='two nails bent straight again|a saw with a new handle|a hatchet|a list of lengths cut|a straw hat for the yard|a jar of bow wax|a permit for the yard|an apple saved for the ox|a whistle for the yard gate',
 Canal01Return1='a glove with the palm worn through|a bandage and a pot of salve in a jar|a wooden sword and a real knife|a whistle for the end of a bout|a shirt left to dry|a jug of water for everybody|a strap to be stitched|a list of who owes for lessons',
 Canal02='a book with a stranger\'s name in it|a letter found between two pages|a volume short of its cover|a pot of glue in a jar|a quill and an inkwell|a journal nobody has claimed|a cane by the lamp|a hymnbook|a folio tied in cord',
 Canal02Return1='a map with a corner burnt|a lamp and its oil in a jar|a coil of rope|a lockpick bent straight|a rubbing not yet named|a spade handle, whittled|a tin whistle for the dark|a mug for each of them|a skull somebody brought up',
 Canal03='grain sweepings in a bowl|a miller\'s scoop|a flour jar|a book on millwork|a candle on a tall pot, for the stair|a peg to hold the shutter|a mill receipt, twenty years old',
 Canal03Return1='a cake of grey salt|a salt scoop|a jug with a chipped lip|a feather behind the cup|a contract for six jars of brine|a pair of thick gloves|a pie, one side eaten|a cord with nine knots in it',
 Canal04='a field deed in a dry jar|seed grain in a dish|a silver spoon from a wedding|a ledger of ditches|a riding glove|a gem out of its ring|a hymn copied out neatly',
 Canal04Return1='a skein of twine|a child\'s primer|three pegs and a peg with a face|a bun under a cup|a cracked mug with flowers in it|a tooth in a twist of paper|a button tin and a lace end|a small drum with one skin',
 Canal05='a crab claw|a fishing cord|a mug of cold tea|a wet shirt over the edge|a mussel shell for a saucer|an oar peg',
 Canal05Return1='a bundle of split straw|a reed flute|a frog leg on a leaf|a hat half woven|a scraper made from a shell|a snail pot|a knife worn thin|twine in a ball',
 Canal06='a barometer jar of leeches\' water|a sea chart, one corner burnt|a sailor\'s letter|a carved tusk|a horn from some ship|a pillow brought up from the lower room|a volume on tides|a pipe and its ash|a jar of green shell',
 Canal07='two tankards from the watch room|a boot being waxed|a glove with a burnt thumb|a list of the night watch|a whistle on a thong|a pot of nails|a child\'s wooden sword and a real dagger out of reach',
 Canal08='yesterday\'s receipts|a tomato too soft to sell|a small coin that is not real|a basket with a broken handle|a peach stone in a saucer|a price list, crossed out twice|a carrot with two legs, kept for luck|a scoop from the stall',
 Canal08Return1='a fish knife|a crock with writing nobody can read|a wine bottle with a candle in it|a leek or two|a letter that came by the wrong boat|a porter\'s strap|a mug from every tavern on the dock|a sugar twist',
 Canal09='a chisel wrapped in a rag|a pattern cut from paper|half a carved spoon|a mallet head|a book of joints with thumb marks|a pot of glue gone hard|a sketch, a drawing of a chair',
 Canal10='a cup on the stair ledge|a pail for the cistern|a very small cushion|a candle end|a poem, folded in a novel|a jar of water with a flower in it|a dish of moss',
 Canal11='a pin in a saucer|a plate of figs, or something like fruit|a spare hinge|a clay bird|a neighbour\'s jug, not yet returned|a letter begun twice|a jar of marsh honey',
 Canal12='a list of the field hands\' pay|a bottle from the good year|a quill cut for a left hand|a water tally|a silver cup|a saltrice stalk pressed in a book|a jacket sent up to be mended',
 Canal13='a mended bowl|a lute string on its peg|a hymnbook with a leaf in it|a pair of felt shoes|coins sewn into a pillow|an egg in a cup|a sour apple',
 Canal14='the gang\'s tally, cut on a stick|a sickle and a rag|nine spoons, no two the same|a drum for calling the gang|pay money in a bowl|a straw hat for each of them|a flask that goes out to the field',
 Canal15='a gutting knife|a crab under a basket|a fish head for the pot|cord for a torn mesh, and a mug|a stone with a hole, on a thong|a paddle peg|a shell full of nails',
 Canal16='five bowls stacked by the smallest hand|a rubbed whistle|a flute that plays three notes|a tally of days|a grain sack\'s worth of crumbs and bread|a rolled mat and a pillow|dried mud on one boot',
 Canal16Stilt='a skinning knife|a long glove, still slimy|a crock of brine and salt|a skin drying on a peg|a lamp for the night lines|a mug of hot broth|a cord with forty knots',
 Canal17='leaves drying on a dish|a paddle for the drying racks|a jar of moss|a frog\'s skull|a field hand\'s spare shirt and a rag|a basket of herbs|a story book in Jel',
 Canal17Stilt='a peg for beating the weft|dyed straw in three bowls|a pattern in knotted cord|a knife for splitting reed and straw|a small mat under the jug|a flower to match a red|a cup of black water',
 Canal18='a turtle doll|a gourd rattle|a leaf plate|somebody else\'s bowl|a flute with a chewed end|an egg shell painted blue|a claw on a thong|a mushroom on a string of twine|a dish of small shells sorted by size',
 Canal18Stilt='two cups that never leave the table|a cane|a pipe they share|one pillow, much mended|old coins from three kings|a spoon for him, a ladle for her|a cake cut in two',
 Canal19='a blue chip of glaze in a saucer|a silver goblet with a repair|a folio of house drawings|a jar of blue glaze|a wreath of blue flowers|a small lamp shaped like a boat|an unpaid invoice',
 Canal20='a scraper and a hide peg|a jar of tan bark|a strip of soft leather|a pelt too small to sell|a knife for skins, wrapped|soap, a great deal of soap|a boot sole cut to size|flowers against the smell',
 Canal21='a hymn she knows by heart|a candle for each of the dead|a cane with a worn grip|a loaf she will give away|a saint\'s book|a small garland|a feather from the shrine court',
 Canal22='one cup|one bowl, one spoon|a deposition, folded small|a clean shirt for the hearing|a candle stub|a letter not yet opened|half a pie',
 Canal23='a diver\'s knife|a pearl shell, empty|a child\'s drum|a breathing gourd|a cord marked by the fathom|a coin green from the water|a pot of warm soup|a toy fish|a broken jar from the river bed',
 Canal23Stilt='a very small knife, very sharp|a coin that is not theirs|a lockpick inside a flute|a glove for one hand|a ferry token and a ticket|a mug by the window|rings of twine to practise knots',
 Canal24='the ferry tally|a ticket stub or two|a horn for fog|a docker\'s thong|a river chart with his own marks|a wet boot|a flask under the pillow|a rope\'s end|a fare paid in eggs|a dead man\'s hat, never claimed',
 Canal24Return1='willow bark in water|a basket no bigger than a cup|a half made basket|a cutting knife|a pattern worked in straw|a basket\'s broken handle|a stool peg|an order written on bark paper',
 Canal25='a chipped Velothi jar|an amber bee|a rubbing of an old door|a potsherd with teeth marks, in a dish|a forged certificate|a ledger with two sets of figures|a shard under a cup|a book on dead kings|a silver bowl marked down twice|a skull with a price on it',
 Canal25Return1='a fallen garland|a glove on the newel|an umbrella plant leaf in a jar|a lamp set for the turn of the stair|a cracked bottle|a map of the upper pass|a poor drawing of a dog|a jar of spare pegs',
 Canal25Return2='a skull nobody has explained|a lute with four strings|a novel left open face down|a plate for one|a crust and some cheese|a view drawn from the window, on paper|a letter to a brother|a jar of ink made at home',
 Canal26='wax for the shuttle|a book of patterns|a flower steeped for red|a lump of clay on a cord|a finished sleeve and a coat|a customer\'s gown|lace pinned to a pillow|linen folded square|a loom peg|a spoon stained blue|a basket of ends|a measuring cord with silver at one end',
 Canal27='a bowl with a spoon standing in it|a flute in a rag|a poor man\'s silver ring dish and a gem of glass|a stone lamp|a saucer of ash|a hymn on the back of an invoice|a mushroom, sliced to dry',
 Canal28='a mallet with a split face|a caulker\'s twine|pitch in a crock and a paddle to stir it|a boat model, a toy for now|a plan on oiled paper|a handful of copper nails|a saw with a cork on its teeth|wood dust in every cup',
 Cardruhn='a book that lies where the prayer book should|a letter closed with the house\'s wax|a freight manifest|a silver jug from the old country|a contract in two hands|an ancestor\'s glove|a cargo list for the Queen|a glass of flin gone flat, and its bottle|a tusk with a silver foot',
 ConclaveOne='a cracked soul gem|a scroll that hums|a dish of void salts|a volume on small fires|a burnt glove|a quill that will not stay down|a lesson copied out badly on paper|cold tea beside a warm jar',
 DockTavern='a game left in a tankard|a tab kept on a tally|a sailor\'s flute, left for a debt|a drum with a wine ring on it|a lost hat|a plate of crab|the good bottle|a notice about spitting, on paper|a cook\'s ladle|a pie for whoever pays first|a key ring under a mug|a list of guests with false names',
 GuildGranary='a grain scoop|a tally of sacks|a mages\' book nobody dares move|a sample of saltrice in a dish|a mouse hole stopped with a rag|a factor\'s ledger|a jug for the porters|a burnt ring in the wood under a plate|a ladle for weevils',
 HideStore='a hide with a brand cut out|a flask of something stronger than it looks|a wolf pelt gone stiff|a ledger that skips a week|a silver spoon wrapped in leather|a lockpick|a receipt with no name|a skinning knife|a horn|a stuffed fowl',
 MerchantHall='a contract waiting for a witness|a ledger with a marked page|a broker\'s silver cup|samples of grain, dish by dish|a chart with a bad bar inked in|two quills and one inkwell|a letter from Tear|a petition against the new toll|an invoice nobody will admit to|a map of the south landings|a bottle to close a deal|wax, two colours|a certificate of measure|a glove dropped in a hurry|a manifest three pages long|a list of late ships',
 MothArms='a helm strap|a list of what is short|a dagger with a notch|leather for grips|a glove with steel in it|a jar of wax for blades|an axe waiting for its handle|a permit for each spear|a drill book',
 MothBarracks='a boot and its rag|a letter from home|a lute nobody can tune|a bet left in a tankard|a dagger being polished|a drawing of somebody\'s sister|a sock being darned and a shirt|a jug passed round|a bandage|a novel read by all eight|a whistle for the turn of the watch|an apple core',
 MothBond='a tray with a crust and a cup|a confiscated flute|a deposition|a list of prisoners\' things|a lockpick, bagged|a shoe with a false heel|a judgement not yet read out|a stolen silver plate|a key on a thong',
 MothCaptain='a report he has not signed|a map of the patrols|a silver goblet, a gift|a dagger for letters|a moth wing under glass, in a dish|a flask in the drawer|a letter from Mournhold|a robe and a clean shirt|a letter half burnt',
 Nine='a candle for Kynareth|a loaf for Mara|a hammer for Zenithar|a coin for Julianos|a flower for Dibella|a book for Akatosh|a feather|a hymnbook with a broken back|a sick bed\'s bowl and a rag|a robe with a patched hem|a list of the last nine who came|wine for the feast|a letter from the Imperial City',
 NineReturn1='a pilgrim\'s boots|a rent list|a hymnbook lent to every room|a jug with the chapel\'s mark|a shell from Topal Bay|a note left for the next guest|a cane left behind|a razor knife and soap|a child\'s toy, forgotten|a prayer on a scrap of paper|a bowl of apples, one each|a travelling coat',
 OldKeep='the bounty book|a warrant and a warm mug|a dagger marked as evidence|a report with a boot print on it|a map with pins and one coin|a cold pie|the sergeant\'s pipe|a list of names, some struck out|a deposition from a liar|a ring of rope|a judgement in a fine hand|a cane taken from a thief|a whistle|a candle burnt at both ends|a flute found on a drowned man|a petition about a goat|a permit to carry an axe|a bottle marked as evidence and half gone',
 OldKeepReturn1='a bow string on a peg|a tankard with a name cut in it|a shirt with a hole over the ribs|a letter written for a man who cannot write|a glove being oiled with wax|a loaf with a knife in it|bandages|a drum for the change of watch|a lucky claw|a game of coins|a wooden doll for somebody\'s daughter|an axe being ground|a novel with the best page missing|a flask shared by four|a pair of dry boots at last|a hat won at cards|a jar of leeches\' water|a saint\'s hymn, for bad nights',
 ResinShop='amber in three colours|a mortar|a crock of pitch|a dish of tears from the tree, like amber|a small knife for tapping bark|a recipe for a cough, on paper|a flask that must not be shaken|a jar of moss|dried herbs|a book of roots|a spoon nobody may eat with|a customer\'s bottle, unpaid|a lamp with a blue flame|a leaf for each ailment|a pestle worn to one side',
 ResinShopReturn1='bunches of herbs|one good leaf in a dish|a crock sealed with wax|a drying list|a root cut open|a bucket of bark|a rag tied over a jar|a hat against the drips',
 Riana='a book with three markers in it|a reader\'s candle|a catalogue on loose paper|a novel somebody has argued with in ink|a petition for a longer lease|a volume in Jel|a quill left behind|a poem on a receipt|a reading lamp|a primer for grown men|a list of who may borrow',
 SaintRoris='a bone in a silver dish and a skull|a bandage from a cured hand|a petition in a child\'s writing|a candle burnt to the plate|a crutch of a cane, no longer needed|a clay foot|bread for the poor|a garland gone brown',
 SaintRorisReturn1='a healer\'s bowl|clean linen|a fever list|a hymn with two endings|a robe to be let out|a bone handled knife|a jar of honey for burns|a novice\'s primer, scribbled in|a cough bottle|a refectory loaf|a plate for the absent brother|a saint\'s report, copied fair|a sleeping cup',
 SaltriceQueen='a chart of the inner sea|a brass horn|the master\'s silver cup|a weevilled biscuit and a crust|a cargo manifest|a parrot\'s feather|a scrimshaw tusk|a coil of rope|a shark tooth|a lamp on a thong|a lucky boot|a letter for every port',
 StoneMarket='grain from three dealers, dish by dish|a tally stick|a false measure of clay|a complaint, a petition with nine marks|a scoop on a cord|a ruling carved small on bark|a jug for whoever waits|a book of measures|a coin cut in quarters|a glyph rubbing|a crab somebody tried to sell|an egg against a feather',
 TearFactors='a letter from Tear|a manifest in two scripts|a bottle of sujamma ale|a travelling inkwell|a chart of the coast road|a fine glove|a silver plate brought from home|a novel about home|a contract, unsigned|a pillow of his own',
 ThornPalace='a petition with a hundred marks|a map of field and ditch|a deed older than the house|a judgement tied in cord|a silver ewer|a bowl of fruit nobody dares touch|a ledger of water rights|a letter from the Hlaalu, opened|a hymn to the city|a council wine and its goblets|a lace cuff left behind|a speech on paper, much crossed out|a report on the sick trees|a chart of the canals|a gem given as a gift|a book of precedents|a drawing of a bridge not built|a wreath for a dead canon|a certificate of birth|a quill, chewed|a glove for hawking and a feather|a feast list|a contract for the lamps|an old king\'s coin|a folio of plans|a petition from the divers|a cold plate for the clerk|a receipt for a statue',
 TollClerk='a stack of permits|a wax stick|a wet manifest|a toll list nailed up once, now on paper|a coin that rang false|a clerk\'s apple|a ledger ruled in red|a letter of complaint|a penknife and three quills|a certificate with a forged hand|a cushion gone flat|a bribe, a very good cheese',
 TollClerkReturn1='a letter copied four times|a blot and a rag|a copyist\'s candle|ink in a shell|a folio waiting for its cover|a novel hidden in a report|a bun with inky thumb marks|a volume of old tolls',
 TwoLanterns='a lantern\'s spare candle|a silver goblet, one of a pair|an ancestor\'s ring dish and a gem|a letter from Blacklight|a book of house songs|a robe laid out for company|a bottle kept for a wedding|a hawk\'s feather|a deed to a field under water|a lute from Balmora|a pressed fire petal, a flower|a cup with a lip mark|a poem to somebody not named, a letter never sent|a dish of sugared fruit|a hound\'s tooth|a ledger of small loans',
 TwoLanternsReturn1='a cook\'s apron|a jug of milk|a servant\'s primer|a plain clay cup|a pair of house shoes|a mended doll|a darned shirt|a bucket and soap|a list for market|a borrowed novel|a crab for supper|a grandfather\'s pipe|an old hat for rain|a jar of coins for a journey|a letter read many times|a spare lamp',
 Ulvarys='a roll, a paper with days added in a second ink|a freight ledger|a tally of bales|a sample of tundra linen|a silver inkwell|a factor\'s glove|a manifest with a wine stain|a letter from the Queen\'s master|an invoice pinned by a dagger|a shipping map|a receipt for a bribe, plainly written|a bottle from the last cargo|a contract with the Conclave|a bowl of foreign fruit|a broken jar, claimed for twice|a clerk\'s cold soup|a certificate of loss|a grain sample|a chart weighted with a coin',
 Vicecanons='a land register|a water ruling|a deposition|a petition for a ditch|a dagger with a ticket on it|a judgement awaiting wax|a map of drowned fields|a list of witnesses|a jug and three cups for the hearing|a glove found by the lock|a cane|a contract cut in two',
 Votives='a candle for each saint|a wreath to order|a clay hand|a garland half tied|a prayer, a hymn, by the sheet|a dish for coins, on trust|a cup of tea gone cold',
 WestForge='a hammer with a new handle|a hinge, still blue|a jar of nails by size|a burnt glove|a pair of tongs|a bucket with a crack|an order for forty pegs|a flower somebody left for Huzei|a drawing of a gate|a leather apron|a mug of beer, warm|a horseshoe\'s ingot|a letter in two languages',
)

EAT = '''a loaf with the crust off|cheese under a bowl|an apple cut in four|a jug of ale|last night's soup|a ladle across the pot|a cabbage|two potatoes in their skins|a tomato and a knife|a leek, washed|garlic|a crock of butter|a crab on a plate|a fish on a leaf|a pie with one slice gone|a mug left to drain|carrots with the earth on|an egg in a cup|honey in a jar|a sweet cake|a flask of wine|a kettle gone cold|bread broken by hand|herbs in a mug|a dish of mushrooms|flour in a bowl|a crust for the birds|salt in a shell|a pitcher of water|a plate wiped clean with bread|a bottle with an inch in it|a roast fowl's bones on a platter|a gourd, halved|a bun in a rag|stew for two in one bowl|wheat in a dish|a spoon in the honey|milk under a saucer|a beaker of sour beer|snails\' shells in a bowl'''.split('|')
KEEP = '''a candle end|a letter|a ball of twine|a cup with no handle|a shell|a clean rag|a book with its place kept|a feather|a coin or two|a small lamp|a pipe|a flower in a bottle|a glove|a jar with a stopper|soap in a dish|a piece of lace|a peg|a pillow|a basket of odds and ends|a hat|a spoon|a folded shirt|a knife|a lump of wax|a wooden toy|a mug|a list|a saucer of buttons\' shell|a leather strap|a jug of water|a carved horn|a bowl of nothing much|a cracked jar|a novel|a cushion|an amber drop|a whistle'''.split('|')
WRITE = '''a quill|an inkwell|a ledger|a letter half written|a folded map|a list with things struck out|a candle for late work|a receipt|a contract|a rolled chart|blotted paper|a book held open by a cup|a report|a certificate|a volume with a loose cover|wax|a permit|a small knife for quills|an old journal|an invoice|a mug gone cold|a folio tied with cord|a register|a petition'''.split('|')
WORK = '''a hammer|a saw|a jar of nails|twine|a chisel|a rag stiff with wax|a mallet|a knife|a bucket with a rope handle|a broken hinge|a coil of cord|a leather strap|a mug by the work|a spade's worn blade|an axe head|a rivet or two|a candle to work by|pegs, freshly cut|tongs|gloves'''.split('|')
GIVE = '''a candle|ash in a silver bowl|a flower|a feather|a cup of wine|an egg|a coin|a garland|bread|a shell|a small skull|honey|fruit|a lock of flax in a dish|a hymn on paper|amber|a sprig, a leaf from the Hist|a wreath|a clay cup|salt in a dish|a knife that was theirs|a glove that was hers'''.split('|')
SEP = '. Here: '
DECK = dict(household=KEEP, kitchen=EAT, papers=WRITE, tools=WORK, offerings=GIVE)
# Houses that took a new use, and floors with a holder of their own.
OWN.update({
 'Canal01': 'a list of boats and what each may load|a half shaped stave and a knife|a peg to string a bow on|a quill with its feather gone|a map of the timber camps|a receipt for forty planks|wax for bow cord|a saw with one new tooth|a mug with wood dust in it',
 'Canal01Return1': 'a wooden sword and its strap|a bandage, washed and rolled|a glove with the palm worn through|a list of who owes for lodging|a shield strap to be sewn|a flask passed round|a boot with a coin under the insole, says its owner|a tooth, knocked out in practice|a whistle to stop a bout',
 'Canal02': 'a book with a family\'s name cut out|a folio of house drawings|a novel with its end torn off|a letter from a house that burnt|a price list, crossed out twice|a feather for a bookmark, in a hymnbook|a primer with five owners\' names in it|a lamp set well away from the paper|a journal bought for its cover',
 'Canal02Return1': 'a map drawn from memory|a coil of rope with one bad yard marked|a lamp with a shutter|wall marks copied out on paper|a potsherd in a dish|a list of who went down and who came up|a hammer and three pegs|a boot full of grit|a flask, the third one this month',
 'Canal03Return1': 'a cake of grey salt|a salt scoop|a jug with a chipped lip|a knife for trimming hides|a contract for six jars of brine|a pair of thick gloves|a tally of hides by the boat|a cord with nine knots in it|soap that has not helped',
 'Canal04Return1': 'soap cut in squares|a coin found in a shirt|a button tin and a lace end|a letter gone soft in the wash|a list of bundles|a key ring and a peg|a tooth in a twist of paper|a glove whose partner never came',
 'Canal04Return1.1': 'soap in a crock|a shirt with a watchman\'s number on it|three pegs and a peg with a face|a jug for rinsing|a flat iron and a hot coal|a linen list from the palace|a sleeve pinned to its coat|a dish of ash for the lye',
 'Canal04Return1.2': 'a map of Kharraluhl, with a door inked in|a lamp, full and trimmed|a letter that begins "when you are back"|his other glove|half a pot, cleaned|a mug washed and put back|a coin for luck, left behind|a journal with nine blank pages',
 'Canal04Return1.3': 'two lists of the same crates|ink in two colours|a pot of paste and a knife|a quill cut very fine|a manifest with one line too many|a candle burnt right down',
 'Canal05': 'a sling for an arm, made from a shirt|a lump of river stone and a hammer|a potsherd in a dish|a spade worn to half its length|a mug of cold tea|a map of the lower stairs|a peg off a tent|a bottle for the pain, half gone',
 'Canal05Return1': 'eleven hats and a list of whose|a flute left for a tab|a glove that nobody asks for|a cane, its silver top loose|a coin that is not real|a letter found under a table|a mug from the tavern|a pipe with a chewed end',
 'Canal06': 'samples of saltrice, dish by dish|a grain scoop|a tally of six harvests|a ledger of who paid late|a feather and a coin that weigh the same|a loaf from the new flour|a mouse skull, for a warning|a jar of last year\'s grain|a letter from a village headman',
 'Canal07': 'a boot being waxed|a strap and a mallet|a whistle on a thong|a pot of nails|a glove with a burnt thumb|wine better than a watchman buys|a list of the night watch|a coin put on its edge',
 'Canal08': 'bar iron and a sample nail|a price list for linen by the yard|yesterday\'s receipts|a hinge from up the coast|a chisel still in its grease|a hymn and a garland for the saints|a small coin that is not real|a lace end pinned to paper|a letter from Tear',
 'Canal08Return1': 'a flower steeped for red|a spoon stained blue|a dish of madder root|a shirt dyed twice|a crock with writing nobody can read|linen squares, one of each colour|a glove, green to the wrist|a pattern worked in straw|a price for black, on paper',
 'Canal09': 'lead lumps in a dish of wax|a coin cut in half to look inside|a ledger of short measure|a letter with nobody\'s name on it|a hammer for stamping lead|a certificate of measure|a bowl of grain and one of salt|a glove dropped in a hurry',
 'Canal10': 'a dish of moss|seed in a twist of paper|a pestle and mortar, green inside|a jar of water with a flower in it|a leaf pressed in a book|a list of what grows on the upper pass|a spoon used for planting|a pot of honey for the cough|bark cut in strips',
 'Canal11': 'a family tree on paper, mostly crossings out|a silver spoon with an initial|a list of guests and their grandmothers|a neighbour\'s jug, not yet returned|a letter begun twice|a plate of figs, or something like fruit|a deed to a house in Tear|a jar of marsh honey',
 'Canal12.1': 'a petition on good paper|a judgement copied out fair|a map of the disputed field|a gift of eggs, to be sent back|a sprig from the Hist in a cup|a book of field law|a plain mug|a deposition with a thumb mark',
 'Canal13': 'a dish of shell discs|a drill bow and its cord|a brass plate polished on one side|a coin green from the water|a feather and a claw, strung|a pot of glue|a pattern in knotted cord|a gem of glass',
 'Canal13.1': 'a list with no names on it|a coin pile and a candle|a sugar twist, not for tea|a knife under a glove|a lockpick|a mug for whoever is on the door|a receipt, burnt at one end',
 'Canal22': 'a judgement to argue with|two mugs, one for each side|a primer of speeches|a quill with a bitten end|a deposition, folded small|a bowl of fruit for a pupil who does well',
 'Canal22.1': 'a judgement not yet read out|a deed closed with wax of two colours|a letter not yet opened|a field map drawn by one side|the same field, on the other side\'s map|a candle stub|a glove, for evidence',
 'Canal25Return1': 'a cracked bottle|a lamp nobody has filled|a poor drawing of a dog|a child\'s shoe|a dead leaf that blew in|a letter for somebody who has gone|a jar of spare pegs|a cup with dust in it',
 'Canal25Return2': 'a jug and a small ladle for filling lamps|a wick knife and a rag|a list of lamps and lanes|a lantern glass, cracked|a flask for the cold hour|a glove black with soot|a crust and some cheese|a whistle on a horn peg|wax in a dish',
 'Canal25Return2.1': 'a drawing of a carved stone|a rubbing of an old door|a letter from Tsonac|a journal of the road|a quill packed in straw|a map with one ruin ringed|a clean cup, upside down',
 'Canal26.1': 'a shirt sleeve woven too narrow|yellow ends in a bowl and a knife|a basket of straw|a pattern on paper, much rubbed|a peg for the loom',
 'Canal27': 'a bandage, boiled and rolled|a bowl with a spoon standing in it|a flask of something bitter|a dish of poppy heads and a pestle|a stained apron|a list of who has the fever|a jug of boiled water|a candle for the night visit|garlic on a cord',
 'Canal27.1': 'a mug with a bent spoon|a doll, lent|a book read four times|a flute played badly|a bandage tin|a bowl of broth going cold|a letter home, in somebody else\'s writing|a cane by the bed',
})

SAME = {'fish, rice and a jug': 'fish, saltrice and a jug', 'spindle and carding combs': 'spindle and carding cards'}          # words no loose piece shows, said another way
BLAND = {'small things in daily use', 'in daily use', "whatever was in somebody's hands", 'put up here and forgotten', 'what is wanted at night', 'the good things, out of reach', 'the tools of the house', 'small tools and spare parts'}


def base(why):
    """The words a row had before anything was told: goods.py keeps its own tables by them."""
    s = why.split(SEP)[0]; return {b: a for a, b in SAME.items()}.get(s, s)


def said(why): return why.split(SEP)[1] if SEP in why else ''


def words():
    w = json.loads((Path(__file__).resolve().parents[3]/'kits/core/furnish/words.json').read_text()); return set(w['held'].split()), set(w['none'].split())


def names(text, S):
    out = []
    for w in re.findall('[a-z]+', text.lower()):
        k = next((k for k in (w, w[:-1] if w.endswith('s') else w, w[:-2] if w.endswith('es') else w) if k in S), None)
        if k and k not in out: out.append(k)
    return out


def tell(k, things, taken=None):
    """Give every row that lies on a top its own things. The same room is told the same each time."""
    b = k if k in OWN else k.split('.')[0]; r = random.Random(sum(ord(c)*(i+3)**3 for i, c in enumerate(k))); own = OWN.get(b, '').split('|') if b in OWN else []; part = [x for x in own]
    r2 = random.Random(sum(map(ord, b))); r2.shuffle(part)
    if '.' in k: c = len(part)*int(k.split('.')[1])//4+2; part = part[c:]+part[:c]
    D = {g: r.sample(d, len(d)) for g, d in DECK.items()}; i = {g: 0 for g in DECK}; rows = [q for q in things if q.get('role') == 'goods' and q['goods'] in DECK and 'on' in q['put'] and q.get('of') != 'arms']; mine = 0
    for q in rows:
        was = base(q['why']); q['why'] = SAME.get(was, was); n = max(dict(few=2, some=3, full=4)[q['amount']], 3*(q['goods'] == 'offerings')); got = []; g = q['goods']; H = words()[0]
        while len(got) < n:
            if mine < len(part) and g != 'offerings' and len(got) < 2: x = part[mine]; mine += 1
            else: x = D[g][i[g] % len(D[g])]; i[g] += 1
            if set(names(x, H)) & {w for y in got for w in names(y, H)}: continue
            got.append(x)
        for _ in range(9):          # no two rooms of the city tell the same
            line = ', '.join(got[:-1])+' and '+got[-1]
            if taken is None or line not in taken: break
            got[-1] = r.choice([x for x in D[g] if x not in got and not set(names(x, H)) & {w for y in got[:-1] for w in names(y, H)}])
        if taken is not None: taken.add(line)
        q['why'] += SEP+line
    return things


def main():
    import furnishing; H, N = words(); seen = {}; bad = []; taken = set()
    for v in [x for o in OWN.values() for x in o.split('|')]+sum(DECK.values(), []):
        if not names(v, H): bad.append(v)
        if names(v, N): bad.append((v, names(v, N)))
    for f in sorted((ROOMS/'furnish').glob('*.json')):
        d = json.loads(f.read_text()); tell(f.stem, d['things'], taken); f.write_text(furnishing.text(d))
        for q in d['things']:
            if said(q.get('why', '')): seen.setdefault(said(q['why']), []).append(f.stem)
    twice = {k: v for k, v in seen.items() if len(v) > 1}; print(len(seen), 'rows told,', len(twice), 'told twice,', len(bad), 'phrases to mend'); [print(' ', b) for b in bad]; return bool(bad or twice)


if __name__ == '__main__': sys.exit(main())
