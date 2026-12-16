# -*- coding: utf-8 -*-
"""All page content for the Reliable Source Plumbing site. Facts come from the current site."""

PHONE = '289-233-7221'
TEL = '+12892337221'
EMAIL = 'reliablesourceltd@gmail.com'
DOMAIN = 'https://reliablesourceplumbing.ca'

DIMS = {
 'van-casa-loma':(1280,1707),'truck-casa-loma':(1280,1707),'service-van':(1200,1368),'service-van-side':(1280,500),
 'plumber-with-van':(1200,1600),'van-at-home':(1280,714),'service-truck':(870,480),'camera-tech':(1280,1556),
 'camera-tech-2':(870,480),'camera-monitor-roots':(1200,1600),'camera-reel':(1280,1707),'camera-monitor':(1280,1707),
 'drain-machine':(870,480),'drain-snaking':(900,1600),'drain-snaking-2':(900,1600),'drain-trap':(900,1600),
 'toilet-snaking':(1200,1600),'kitchen-drain':(900,1600),'jet-nozzle':(870,480),'hydro-1':(1200,1600),'hydro-2':(1200,1600),
 'hydro-3':(1200,1600),'rough-pex':(870,480),'rough-crew':(1280,1707),'rough-manifold':(1200,1600),'rough-tankless':(1200,1600),
 'rough-walls':(1200,1600),'rough-walls-2':(1200,1600),'rough-framing':(1200,1600),'rough-framing-2':(1280,1707),
 'rough-tub':(1280,1707),'underground':(1280,1707),'underground-2':(1280,1707),'excavation':(1280,1707),
 'water-meter':(900,1600),'water-heater':(1200,1600),'sump':(1200,1600),'sump-2':(1200,1600),'ice-machine':(1200,1600),
 'grease-interceptor':(1200,1600),'shower-fixture':(870,480),'wsib':(500,251),'skilled-trades-ontario':(1024,313),
 'blog-grease':(1280,853),
}

ALT = {
 'van-casa-loma':'Reliable Source Plumbing & Drains van parked at Casa Loma in Toronto',
 'truck-casa-loma':'Reliable Source service truck in front of Casa Loma',
 'service-van':'Reliable Source Plumbing & Drains service van with the wolf mascot wrap',
 'service-van-side':'Side of the Reliable Source Plumbing service van',
 'plumber-with-van':'Reliable Source plumber standing beside the service van',
 'van-at-home':'Reliable Source van parked outside a customer\'s home',
 'service-truck':'Reliable Source Plumbing service truck on a call',
 'camera-tech':'Plumber running a sewer camera reel into a drain',
 'camera-tech-2':'Plumber setting up drain camera inspection equipment',
 'camera-monitor-roots':'Drain camera monitor showing tree roots inside a sewer pipe',
 'camera-reel':'Sewer camera reel set up for a drain inspection',
 'camera-monitor':'Drain camera monitor showing the inside of a pipe',
 'drain-machine':'Drain snaking machine set up at a clogged fixture',
 'drain-snaking':'Drain line being cleared with a snaking cable',
 'drain-snaking-2':'Drain snaking machine in use on a blocked drain',
 'drain-trap':'New P-trap installed under a sink after a drain repair',
 'toilet-snaking':'Toilet drain being cleared with a drain cable',
 'kitchen-drain':'Replaced kitchen sink drain piping',
 'jet-nozzle':'Hydro-jetting nozzle spraying high-pressure water',
 'hydro-1':'Plumber hydro-jetting a drain line',
 'hydro-2':'Plumber feeding a hydro-jetting hose into a drain',
 'hydro-3':'Hydro-jetting machine set up beside a floor drain',
 'rough-pex':'Colour-coded water supply lines in a plumbing rough-in',
 'rough-crew':'Two Reliable Source plumbers working on a bathroom rough-in',
 'rough-manifold':'Hot and cold water lines run neatly through a wall during rough-in',
 'rough-tankless':'Water supply rough-in beside a wall-mounted water heater',
 'rough-walls':'Supply and drain lines roughed in through open stud walls',
 'rough-walls-2':'Plumbing rough-in running through framed walls',
 'rough-framing':'Open framing with drain and vent piping installed',
 'rough-framing-2':'Plumbing rough-in in a framed and insulated addition',
 'rough-tub':'Plumber connecting a bathtub during rough-in',
 'underground':'New underground drain piping laid in a basement floor',
 'underground-2':'Underground drain lines before the concrete is poured',
 'excavation':'Basement floor opened up for new drain lines',
 'water-meter':'Water service piping with shut-off valves',
 'water-heater':'New piping on a hot water tank',
 'sump':'Sump pump basin being installed in a basement floor',
 'sump-2':'Sump pump pit set in gravel before the floor is restored',
 'ice-machine':'Commercial ice machine connected by Reliable Source',
 'grease-interceptor':'Grease interceptor installed under a commercial kitchen sink',
 'shower-fixture':'Finished shower fixture installation',
 'wsib':'WSIB compliance certificate for Reliable Source Plumbing',
 'skilled-trades-ontario':'Skilled Trades Ontario logo',
 'blog-grease':'Cooking grease in a pan beside a kitchen sink',
}

AREAS = ['Toronto','York','Etobicoke','Mimico','North York','Scarborough','East York','Mississauga','Brampton','Vaughan','Woodbridge','Markham','King City']

SERVICES = [
 dict(id='drain', slug='drain-snaking-repairs', name='Drain Snaking & Repairs', short='Drain Snaking',
  title='Drain Cleaning, Snaking & Repairs Toronto | Reliable Source',
  meta='Drain cleaning in Toronto: clogged drains cleared and repaired by licensed plumbers. Sinks, tubs, toilets, floor drains and sewer lines. Call 289-233-7221.',
  h1='Drain Snaking <em>&amp;</em> Repairs in Toronto',
  lede='Drain cleaning for homes and businesses across the GTA: slow, clogged or gurgling drains cleared properly and repaired where needed.',
  card='Clogged, slow and gurgling drains cleared properly and repaired where needed.',
  imgs=['drain-snaking-2','toilet-snaking','drain-trap','kitchen-drain'],
  intro=[
   'Most clogged drains start small: hair and soap in a tub, grease and food in a kitchen line, or roots finding their way into an older sewer pipe. A drain snake is a flexible steel cable that breaks through the blockage and pulls it out, so water can flow again.',
   'Our plumbers start by working out where the blockage is and what caused it. Where it is needed, a camera inspection shows the inside of the pipe on screen, so the recommendation is based on what is actually there, not a guess.',
   'If the pipe itself is the problem, such as a sagging section, a cracked fitting or a failed trap, we quote the repair before starting and carry it out to the Ontario Building Code.'],
  signs_h='Signs you need a drain cleared',
  signs=['Water drains slowly from a sink, tub or shower','Gurgling sounds after you flush or drain a fixture','The same clog keeps coming back after a quick fix','Bad smells from a drain that do not go away','Water backs up into a tub, floor drain or another fixture'],
  incl_h='What the service covers',
  incl=['Kitchen, bathroom and laundry sink drains','Tubs, showers and toilets','Basement floor drains and main sewer lines','Camera inspection when the cause is not clear','Trap, fitting and drain pipe repairs','Advice on preventing the next clog'],
  steps=[('Assessment','A licensed plumber finds where the blockage sits and what is feeding it.'),('Camera check','We look inside the line so the fix matches the problem.'),('Clear the line','The cable breaks up and removes the blockage and flow is tested.'),('Repair if needed','Any damaged pipe or fitting is quoted first, then repaired.')],
  faqs=[
   ('What is drain snaking?','A plumber feeds a flexible steel cable into the drain. The cable head breaks through the clog and pulls it out, which restores normal flow without chemicals.'),
   ('When should I call a plumber instead of trying myself?','A basic hand snake can handle a simple clog near the fixture. Call a plumber when the drain keeps clogging, more than one fixture is slow, water is backing up, or there is a persistent smell.'),
   ('How long does drain snaking take?','A simple clog near a fixture is usually quick. A blockage deep in the main line, or one caused by roots, takes longer because the line has to be cleared in stages and checked on camera.'),
   ('How much does drain snaking cost in Toronto?','It depends on which drain is blocked, how far down the blockage is and how severe it is. Our diagnosis fee is $100, and you approve the price before any work starts.'),
   ('Is drain snaking or hydro-jetting better?','Snaking clears a specific blockage. Hydro-jetting washes the full pipe wall clean of grease and scale. We recommend one or the other after looking at the line on camera.'),
   ('Is the work guaranteed?','Yes. Repairs carry a 1-year warranty unless your quote or invoice states otherwise.')]),
 dict(id='camera', slug='drain-camera-inspection-service', name='Camera & Locating Services', short='Camera & Locating',
  title='Drain Camera Inspection & Locating Toronto | Reliable Source',
  meta='Sewer camera inspection and line locating in Toronto. See blockages, roots and broken pipe on screen before any repair is quoted. Call 289-233-7221.',
  h1='Camera <em>&amp;</em> Locating Services in Toronto',
  lede='A sewer camera shows exactly what is happening inside your drain, and locating pinpoints where it is, before anyone cuts a floor or digs.',
  card='See the footage on screen and know exactly where the problem sits.',
  imgs=['camera-tech','camera-monitor-roots','camera-monitor','camera-reel'],
  intro=[
   'Recurring clogs, slow drains and backups all look the same from above the floor. A camera inspection sends a small waterproof camera down the line so the plumber, and you, can see the real condition of the pipe.',
   'The footage shows blockages, cracks, root intrusion, buildup on the pipe wall and damaged or collapsed sections. Locating then marks where that spot sits under the floor or yard, so a repair can be planned at the right place.',
   'Repairs are recommended only once the condition of the pipe is understood. Sometimes the answer is a simple snaking, sometimes hydro-jetting, and sometimes a section of pipe needs replacing.'],
  signs_h='When a camera inspection makes sense',
  signs=['Clogs that keep returning after being cleared','Several fixtures draining slowly at once','Backups with no obvious cause','Before buying an older home','Before finishing a basement or starting a renovation'],
  incl_h='What the camera can find',
  incl=['Blockages and foreign objects','Tree root intrusion','Cracked, offset or collapsed pipe','Grease and scale buildup on pipe walls','Sagging sections that hold water','The location and depth of the problem'],
  steps=[('Book','Call or request an inspection online.'),('Inspect','The camera travels the line while you watch the screen.'),('Locate','The problem spot is pinpointed and marked.'),('Recommend','You get a clear next step and an upfront price.')],
  faqs=[
   ('What is a drain camera inspection?','A small camera on a flexible cable is fed into the drain or sewer line. It sends live video to a monitor so the inside of the pipe can be checked for blockages and damage.'),
   ('Do I need a camera inspection for every clog?','No. A simple clog near a fixture may only need snaking. A camera is most useful for recurring clogs, slow drainage across fixtures, repeated backups and problems with no obvious cause.'),
   ('How long does an inspection take?','It depends on the length of the line, where the access point is and what the camera finds. The plumber gives you an estimate once they have seen the property.'),
   ('Can a camera inspection prevent unnecessary repairs?','It shows the actual condition of the pipe, so the recommendation rests on what is visible and not on symptoms alone.'),
   ('Should I get one before buying a house?','It is a sensible check on older Toronto homes, where sewer lines can be decades old. Knowing the condition of the line helps you plan and budget for repairs.')]),
 dict(id='hydro', slug='hydro-jetting-service', name='Hydro-Jetting Services', short='Hydro-Jetting',
  title='Hydro-Jetting Services Toronto | Drain & Sewer Cleaning',
  meta='Hydro jetting in Toronto and the GTA: high-pressure water clears grease, sludge, scale and roots from drains and sewers. Camera checked. Call 289-233-7221.',
  h1='Hydro-Jetting Services in Toronto',
  lede='High-pressure water scours grease, sludge, scale and roots from the full width of the pipe, without harsh chemicals.',
  card='Mainlines scoured clean of grease, scale, sludge and roots.',
  imgs=['jet-nozzle','hydro-2','hydro-1','hydro-3'],
  intro=[
   'A drain snake punches a hole through a blockage. Hydro-jetting (also written hydro jetting) goes further: a nozzle sprays high-pressure water in every direction and washes the pipe wall clean, so the buildup that caused the clog is removed and not just pushed aside.',
   'It works well on kitchen lines coated in grease, older drains narrowed by scale and sludge, and main lines with root intrusion. It is used in homes, restaurants and other commercial plumbing systems, including commercial buildings.',
   'We inspect the line with a camera first. That confirms the pipe is in good enough condition to be jetted and that jetting is the right method for the obstruction.'],
  signs_h='When hydro-jetting is the right call',
  signs=['Clogs return soon after the drain is snaked','Kitchen lines that carry grease and food waste','Slow drainage throughout the building','Frequent backups or bad odours','Preventive cleaning for busy commercial drains'],
  incl_h='What hydro-jetting removes',
  incl=['Grease and fat deposits','Sludge and soap buildup','Mineral scale','Debris and sediment','Some tree root intrusion'],
  steps=[('Assess','A plumber reviews the plumbing and the history of the problem.'),('Camera inspection','The line is checked to confirm jetting is suitable.'),('Jet the line','High-pressure water cleans the pipe from wall to wall.'),('Confirm','Flow is tested and the result is checked.')],
  faqs=[
   ('What is hydro-jetting?','It is a drain cleaning method that uses high-pressure water to flush grease, sludge and debris out of a pipe and clean the pipe walls.'),
   ('Is hydro-jetting safe for my pipes?','It is safe when the line is assessed first and the work is done by experienced plumbers. That is why we inspect by camera before jetting.'),
   ('How long does it take?','It depends on the size and length of the pipe, how easy it is to access and how heavy the buildup is.'),
   ('How often should drains be jetted?','There is no fixed schedule. It depends on the system, how it is used and its history of blockages. Commercial kitchens generally need it more often than homes.'),
   ('Is hydro-jetting better than snaking?','It depends on the problem. Snaking clears a specific blockage. Jetting cleans the pipe walls more thoroughly, which helps when clogs keep coming back.')]),
 dict(id='rough', slug='plumbing-rough-ins', name='Rough-In & Finishing', short='Rough-In & Finishing',
  title='Plumbing Rough-In & Finishing Toronto | Reliable Source',
  meta='Plumbing rough-ins and finishing in Toronto for basements, bathrooms, kitchens and renovations. Built to code, fixtures installed. Call 289-233-7221.',
  h1='Rough-In <em>&amp;</em> Finishing in Toronto',
  lede='From the first supply and drain lines behind the walls to the final fixtures, done to the Ontario Building Code and coordinated with your contractor.',
  card='Basements, bathrooms and renovations, from rough-in to final fixtures.',
  imgs=['rough-crew','rough-manifold','rough-walls','shower-fixture'],
  intro=[
   'Rough-in is the stage where water supply lines, drain pipes and vents are installed before the walls and floors are closed. Getting it right matters, because moving a pipe after the tile is down is expensive.',
   'We review the planned fixtures and the existing plumbing, plan pipe routes and sizing around the layout, then install supply and drainage before finishing work begins. In a renovation that often means rerouting or repositioning existing pipes for the new layout.',
   'Finishing is the other half of the job: setting and connecting sinks, toilets, tubs, showers, faucets, dishwashers and washing machines, then leak-testing everything before we leave.'],
  signs_h='Projects we rough in and finish',
  signs=['Basement bathrooms and basement apartments','Bathroom and kitchen renovations','Laundry rooms and home additions','New homes and commercial tenant improvements','Relocating a toilet, sink, shower or tub'],
  incl_h='What is included',
  incl=['Hot and cold water supply lines','Drain, waste and vent piping','Connections for toilets, sinks, showers and tubs','Dishwasher and washing machine hookups','Fixture and faucet installation','Leak testing before walls are closed'],
  steps=[('Review','We go over the fixture plan and the existing plumbing.'),('Plan','Pipe routes and sizing are set for the layout.'),('Rough in','Supply, drain and vent lines go in before finishing.'),('Finish','Fixtures are installed, connected and leak-tested.')],
  faqs=[
   ('What is a plumbing rough-in?','It is the stage where water supply lines, drain pipes, vents and fixture connections are installed before walls and floors are finished.'),
   ('How much does a rough-in cost?','It depends on the size of the project, the layout, the number of fixtures and the materials. We provide a free, no-obligation quote after assessing the job.'),
   ('How long does a rough-in take?','A simple rough-in takes less time. Larger projects with several fixtures or underground drains can take several days.'),
   ('Can a rough-in be done during a renovation?','Yes. It is common in bathroom, kitchen and basement renovations, and existing pipes can be rerouted for the new layout.'),
   ('Do I need a rough-in for a basement bathroom?','Yes. It prepares the water supply, drainage and vent connections before the bathroom is finished.'),
   ('Do you work with my general contractor?','Yes. We keep in contact with clients and contractors throughout and schedule our work around the other trades.')]),
 dict(id='custom', slug='custom-home-plumbing', name='Custom Homes', short='Custom Homes',
  title='Custom Home Plumbing Toronto & GTA | Reliable Source',
  meta='Complete plumbing for custom homes in Toronto and the GTA: underground drains, rough-in and fixture finishing, coordinated with your builder. Call 289-233-7221.',
  h1='Custom Home Plumbing in Toronto',
  lede='Complete plumbing for custom builds, coordinated with your builder from the underground drains to the last faucet.',
  card='Full plumbing packages for custom builds, scheduled around your builder.',
  imgs=['rough-framing-2','underground','rough-tankless','rough-framing'],
  intro=[
   'A custom home needs one plumbing crew that follows the project from the first trench to the final walk-through. We handle the underground drains, the full rough-in and the finishing, so there is a single point of responsibility for the whole system.',
   'We work from your drawings and fixture schedule, plan pipe routes with the framing, electrical and HVAC trades in mind, and keep the builder updated so each stage is ready when the schedule calls for it.',
   'The same licensed plumbers who maintain commercial and high-rise systems build these homes, and the work is done to the Ontario Building Code.'],
  signs_h='Who we work with',
  signs=['Custom home builders','Homeowners managing their own build','Architects and designers','Renovators adding a storey or an addition','Developers of small infill projects'],
  incl_h='What the package covers',
  incl=['Underground drain and sewer piping','Water service and supply lines','Drain, waste and vent rough-in on every floor','Tub, shower and luxury fixture rough-ins','Fixture, faucet and appliance finishing','Leak testing at each stage'],
  steps=[('Drawings','We review plans and the fixture schedule and quote the job.'),('Underground','Drains are laid before the slab is poured.'),('Rough-in','Supply, drain and vent lines follow the framing.'),('Finishing','Fixtures are set, connected and tested.')],
  faqs=[
   ('When should the plumber be brought into a custom build?','Early, ideally while the drawings are being finalised. Fixture locations and drain routes are much easier to adjust on paper than on site.'),
   ('How is custom home plumbing priced?','From the drawings and the fixture schedule. The price depends on the size of the home, the number of bathrooms and the fixtures selected. Quotes are free and provided before work begins.'),
   ('Do you supply the fixtures?','We install fixtures supplied by you or your designer, and can advise on rough-in requirements for the fixtures you choose.'),
   ('Do you coordinate with the other trades?','Yes. Rough-in is planned around framing, electrical and HVAC, and we keep the builder informed at every stage.'),
   ('Are you licensed and insured for new construction?','Yes. We hold City of Toronto plumbing contractor licence T94-5410854 and are WSIB compliant and insured.')]),
 dict(id='backflow', slug='backflow-prevention-testing', name='Backflow Prevention Testing', short='Backflow Testing',
  title='Backflow Prevention Testing Toronto | Reliable Source',
  meta='Backflow prevention device testing in Toronto for commercial, industrial and multi-residential properties. Annual tests and reports handled. Call 289-233-7221.',
  h1='Backflow Prevention Testing in Toronto',
  lede='Testing and reporting for backflow prevention devices, so your property stays compliant and the drinking water stays protected.',
  card='Device testing and reporting for commercial and multi-residential properties.',
  imgs=['water-meter','grease-interceptor','ice-machine','water-heater'],
  intro=[
   'A backflow preventer stops water from a building flowing backwards into the public drinking water supply. The devices have internal check valves that can wear out with no visible sign, which is why they have to be tested.',
   'In Toronto, the Backflow Prevention Program under the Water Supply By-law requires these devices to be tested at least once a year, and again after installation, repair or relocation. Test reports are submitted to Toronto Water.',
   'We test the device, record the results, and let you know clearly if it passes or needs repair, with a price for any repair before the work is done.'],
  signs_h='Properties that typically need testing',
  signs=['Commercial and retail buildings','Restaurants and commercial kitchens','Industrial and institutional properties','Multi-residential and high-rise buildings','Buildings with fire sprinkler or irrigation systems'],
  incl_h='What the service covers',
  incl=['Annual device testing','Testing after installation, repair or relocation','Test report and device tag','Repair or replacement of failed devices','Reminders so the next test is not missed'],
  steps=[('Book','Tell us the property and how many devices need testing.'),('Test','Each device is tested and the readings recorded.'),('Report','You receive the results and the test report.'),('Repair','Any failed device is quoted, repaired and retested.')],
  faqs=[
   ('What is backflow?','It is water flowing in the wrong direction, from a building\'s plumbing back into the public water supply. A backflow prevention device stops that from happening.'),
   ('How often does a backflow preventer need testing in Toronto?','At least once a year under the City of Toronto\'s Backflow Prevention Program, and also after the device is installed, repaired or relocated.'),
   ('Which properties need a backflow preventer?','The City classifies properties by hazard level. Industrial, commercial, institutional and multi-residential properties commonly require a device. Toronto Water notifies owners when one is required.'),
   ('What happens if a device fails the test?','We explain what failed and quote the repair or replacement. After the work is done, the device is retested.'),
   ('How much does backflow testing cost?','It depends on the number and type of devices. Use our estimator for a guide or call for a firm price.')]),
 dict(id='emergency', slug='emergency-plumber', name='24 HR Emergency Services', short='24 HR Emergency',
  title='24 HR Emergency Plumber Toronto | Reliable Source Plumbing',
  meta='Emergency plumber in Toronto, open 24 hours for burst pipes, sewer backups, flooding and failed water heaters. Call 289-233-7221 now.',
  h1='24 HR Emergency Plumber in Toronto',
  lede='Available at any hour, including nights, weekends and holidays, for burst pipes, sewer backups and failed water heaters.',
  card='Burst lines, sewage backups and failed water heaters, at any hour.',
  imgs=['service-truck','sump','water-heater','plumber-with-van'],
  intro=[
   'When water is coming through a ceiling or sewage is rising in a floor drain, you need a plumber on the way. We answer the phone 24 hours a day, every day of the year.',
   'We ask a few quick questions and may ask you to text photos, so the crew arrives with the right parts. On site the plumber assesses the problem, explains the fix and gives you the price before starting.',
   'After-hours calls carry a $250 fee that is quoted on the phone before we head out. There are no surprises on the invoice.'],
  signs_h='What counts as a plumbing emergency',
  signs=['Burst or frozen pipes','Sewer and drain backups','Major leaks from pipes, toilets or fixtures','Sump pump failure and basement flooding','No hot water from a failed water heater','Loss of water service'],
  incl_h='While you wait for the plumber',
  incl=['Shut off the main water valve if it is safe to do so','Move belongings away from the water','Do not use the affected fixtures','In a condo, contact building management about the shut-off','Text two to four photos of the problem'],
  steps=[('Call','We answer day or night.'),('Intake','A few questions and photos of the problem.'),('On the way','A licensed plumber heads out with the right parts.'),('Upfront price','You approve the price before work begins.')],
  faqs=[
   ('Are you really open 24 hours?','Yes. We answer 24 hours a day, 7 days a week, 365 days a year, including weekends and holidays.'),
   ('How much does an emergency plumber cost?','It depends on the time, the labour and materials, and how complex the repair is. The diagnosis fee is $100 and the after-hours fee is $250, quoted before we head out. The repair price is agreed before work starts.'),
   ('What should I do while I wait?','If it is safe, shut off the main water supply, move belongings out of the way and avoid using the affected fixtures.'),
   ('What needs immediate attention?','Burst pipes, major leaks, sewer backups, flooding, severe blockages and anything that risks serious water damage.'),
   ('Do you handle emergencies in commercial buildings?','Yes. We are licensed and insured for residential, commercial and high-rise work.')]),
]

LOCATIONS = [
 dict(slug='plumber-york', name='York', office='554 Caledonia Rd, York, ON M6E 4V4', street='554 Caledonia Rd', locality='York', postal='M6E 4V4', kind='Head office',
  title='Plumber in York, Toronto | 24 HR Service | Reliable Source',
  meta='Licensed plumber in York, Toronto. Head office at 554 Caledonia Rd with plumbers on call 24 hours for drains, leaks and emergencies. Call 289-233-7221.',
  lede='Our head office is at 554 Caledonia Rd, with licensed plumbers on call 24 hours for York and the surrounding neighbourhoods.',
  imgs=['plumber-with-van','camera-monitor-roots','rough-manifold'],
  body=['York is home. Our head office sits on Caledonia Road, so crews are already in the neighbourhood when a call comes in.',
        'Many houses in this part of Toronto are several decades old, and older homes bring familiar plumbing problems: drains that clog repeatedly, tree roots in the main sewer line, ageing vent and drain piping, and leaks under kitchen sinks. We see these every week and carry the equipment to deal with them on the first visit.',
        'Every job starts with a clear diagnosis and an upfront price. Drain calls include a camera inspection, so you see what we see before deciding on a repair.'],
  problems=['Blocked and slow drains','Tree roots in the main drain','Kitchen sink and fixture leaks','Burst pipes','Old or loose vent piping','Overflowing toilets'],
  faqs=[('Do you have a plumber in York?','Yes. Our head office is at 554 Caledonia Rd in York, and licensed plumbers are on call 24 hours a day.'),
        ('Is emergency plumbing available at night and on weekends?','Yes, including holidays. After-hours calls carry a $250 fee that is quoted before we head out.'),
        ('Which services do you offer in York?','Drain snaking and repairs, camera and locating, hydro-jetting, rough-in and finishing, custom home plumbing, backflow testing and 24 hour emergency repairs.'),
        ('Is this your main office?','Yes. York is the head office, with further offices in Etobicoke and Brampton.')]),
 dict(slug='plumber-etobicoke', name='Etobicoke', office='149 Jeffcoat Dr, Etobicoke, ON M9W 3C4', street='149 Jeffcoat Dr', locality='Etobicoke', postal='M9W 3C4', kind='Etobicoke office',
  title='Plumber in Etobicoke | 24 HR Service | Reliable Source',
  meta='Licensed plumber in Etobicoke with an office at 149 Jeffcoat Dr. Drains, camera inspections, hydro-jetting, rough-ins and 24 hour emergencies. Call 289-233-7221.',
  lede='A dedicated Etobicoke office at 149 Jeffcoat Dr, with a team on call 24 hours for homes and businesses from Mimico to Rexdale.',
  imgs=['rough-crew','camera-tech','underground'],
  body=['Our Etobicoke office on Jeffcoat Drive serves homes and businesses across the area, including Mimico and the neighbourhoods along the lakeshore.',
        'Customers here often call about older homes: drains narrowed by years of grease buildup, tree roots in the sewer line, collapsed drain sections and ageing water heaters. We have also installed backyard drainage to help with spring flooding.',
        'A licensed plumber inspects the problem on site for a $100 diagnosis fee, gives you an upfront quote, and completes and tests the work once you approve it.'],
  problems=['Drain clogs and backed-up drains','Tree root intrusion','Grease buildup in kitchen lines','Collapsed drain lines','Leaks and burst pipes','Water heater replacement'],
  faqs=[('Do you have a plumber in Etobicoke?','Yes. We have a dedicated office at 149 Jeffcoat Dr and a team on call 24 hours a day.'),
        ('Is emergency service available at night or on weekends?','Yes, including holidays. After-hours calls carry a $250 fee that is quoted before we head out.'),
        ('How much does a repair cost?','It depends on the job. You receive an upfront, no-obligation quote before any work begins.'),
        ('Are you licensed?','Yes. We are fully licensed and WSIB compliant for residential and commercial work.')]),
 dict(slug='plumber-brampton', name='Brampton', office='89 Daden Oaks Dr, Brampton, ON L6P 3R9', street='89 Daden Oaks Dr', locality='Brampton', postal='L6P 3R9', kind='Brampton office',
  title='Plumber in Brampton | 24 HR Service | Reliable Source',
  meta='Licensed plumber in Brampton with an office at 89 Daden Oaks Dr. Drain cleaning, camera inspections, installations and 24 hour emergencies. Call 289-233-7221.',
  lede='A Brampton office at 89 Daden Oaks Dr, backed by the full GTA team and answering 24 hours a day.',
  imgs=['service-van','hydro-2','rough-walls'],
  body=['Our Brampton office on Daden Oaks Drive is backed by the full Reliable Source team, so homes and businesses here get the same crews and equipment as the rest of the GTA.',
        'We handle drain clogs, leaks and burst pipes, and use camera inspections to find leaks, cracks and tree root intrusion before recommending a repair. Hydro-jetting clears grease, debris and sludge from lines that keep blocking.',
        'Quotes are free and given before work starts, and repairs carry a 1-year warranty.'],
  problems=['Drain clogs','Leaks and burst pipes','Cracked or root-damaged drain lines','Grease and sludge buildup','New fixture installations','Basement rough-ins'],
  faqs=[('Do you have a plumber in Brampton?','Yes. We have an office at 89 Daden Oaks Dr, backed by the GTA team and on call 24 hours a day.'),
        ('Is there a 24 hour plumber in Brampton?','Yes, including nights, weekends and holidays. After-hours calls carry a $250 fee that is quoted before we head out.'),
        ('How much does a repair cost?','It depends on the job. A free, no-obligation quote is provided before work begins.'),
        ('Are you licensed to work in Brampton and the GTA?','Yes. We are fully licensed and WSIB compliant.')]),
]

SLIDES = [
 ('van-casa-loma','On site at Casa Loma'),('rough-crew','Bathroom rough-in'),('camera-monitor-roots','Roots found on camera'),
 ('underground','Underground drains, new build'),('plumber-with-van','On call across the GTA'),('rough-manifold','Supply lines, run to plan'),
 ('camera-tech','Sewer camera inspection'),('sump','Sump pump installation'),('truck-casa-loma','Casa Loma service call'),
 ('rough-framing-2','Rough-in for an addition'),('grease-interceptor','Commercial kitchen work'),('service-van','The Reliable Source van'),
]

POSTS = [
 dict(slug='toronto-basement-flooding-subsidy-2026', date='2026-11-15', cat='Flood protection', img='sump', read=6,
  title='Toronto Basement Flooding Subsidy 2026: Up to $6,650 Back',
  seo_title='Toronto Basement Flooding Subsidy 2026: Up to $6,650',
  meta='How Toronto\'s Basement Flooding Protection Subsidy works in 2026: what is covered, the maximum for each item, who qualifies and how to apply.',
  excerpt='The City now pays up to $6,650 per property toward backwater valves, sump pumps and more. Here is what is covered and how to claim it.',
  body='''
<p class="lead">The City of Toronto expanded its Basement Flooding Protection Subsidy Program on May 1, 2026. A property can now receive up to $6,650, up from the old maximum of $3,400. If you have been putting off a backwater valve or a sump pump, the numbers have changed in your favour.</p>
<h2 id="what-it-pays">What the subsidy pays for</h2>
<p>The City pays up to 80 per cent of the invoiced cost of each eligible item, up to a maximum for that item:</p>
<div class="table-wrap"><table><thead><tr><th>Eligible work</th><th>Maximum subsidy</th></tr></thead><tbody>
<tr><td>Backwater valve (up to two devices)</td><td>$1,600 per device</td></tr>
<tr><td>Sump pump</td><td>$2,250</td></tr>
<tr><td>Sump pump battery backup</td><td>$300</td></tr>
<tr><td>Pipe severance and capping</td><td>$400</td></tr>
<tr><td>Home plumbing assessment</td><td>$500</td></tr>
<tr><th>Total per property</th><th>$6,650</th></tr></tbody></table></div>
<p>Because the subsidy is 80 per cent of the invoice, a $2,000 sump pump installation returns $1,600. A $2,500 backwater valve would work out to $2,000, but the cap brings it to $1,600. Most homes will not need every item on the list.</p>
<h2 id="dates">Which work qualifies for the new amounts</h2>
<p>The higher amounts apply to eligible work completed on or after November 12, 2025. Each item has a lifetime maximum per property, so a subsidy already paid at your address counts against it.</p>
<h2 id="who">Who can apply</h2>
<ul><li>Registered owners of a single-family home, duplex, triplex or fourplex in Toronto.</li>
<li>Downspouts must already be disconnected from the City sewer, unless the City has granted an exemption.</li>
<li>There can be no outstanding taxes or debts owed to the City when the application is processed.</li>
<li>The contractor must hold a valid City of Toronto business licence when the work is done. Without one, the claim is refused.</li></ul>
<h2 id="how">How to apply</h2>
<ol><li><strong>Have the work done by a licensed contractor.</strong> A backwater valve needs a building permit and an inspection before it is covered over. A sump pump does not need a permit, but the discharge has to empty onto a permeable surface away from the foundation.</li>
<li><strong>Keep the paperwork.</strong> You need an itemised invoice marked paid in full, showing the contractor, the property address and the completion date. A battery backup has to be listed as its own line.</li>
<li><strong>Apply online within two years of the installation.</strong> The City says payment can take up to ten weeks, and incomplete applications are not processed.</li></ol>
<p>Subsidies are first-come, first-served and depend on funding approved each year, so applying does not guarantee payment.</p>
<h2 id="not-covered">What is not covered</h2>
<p>General waterproofing, crack injection and foundation repair are not part of the program. Disconnecting downspouts on its own is not eligible either.</p>
<h2 id="help">How we can help</h2>
<p>Reliable Source Plumbing &amp; Drains holds City of Toronto plumbing contractor licence T94-5410854, which covers all of the eligible work. We carry out the home plumbing assessment, install backwater valves and sump pumps, and give you an invoice set out the way the City asks for it.</p>
<p class="source">Figures are from the City of Toronto's <a href="https://www.toronto.ca/services-payments/water-environment/managing-rain-melted-snow/basement-flooding/basement-flooding-protection-subsidy-program/" rel="noopener">Basement Flooding Protection Subsidy Program</a> page. Check it for the current rules before you apply.</p>'''),
 dict(slug='thanksgiving-grease-clogged-kitchen-sink-toronto', date='2026-10-12', cat='Drains', img='blog-grease', read=4,
  title='Thanksgiving Grease: Why Toronto Kitchen Sinks Back Up After the Holiday',
  seo_title='Why Kitchen Sinks Clog After Thanksgiving | Toronto Plumber',
  meta='Holiday cooking grease clogs kitchen sinks weeks later. Why it happens, how to dispose of grease properly and what to do if the sink is already slow.',
  excerpt='Turkey fat and gravy go down the drain warm and liquid. A few feet later they are not. Here is how to keep the kitchen line clear.',
  body='''
<p class="lead">Every year, the calls start a few weeks after Thanksgiving. The kitchen sink is slow, then it stops draining altogether. The cause is nearly always the same: grease from the holiday cooking.</p>
<h2 id="why">Why grease clogs a drain</h2>
<p>Hot fat is liquid when it leaves the pan. Within a few feet of the sink it cools, coats the inside of the pipe and hardens. Food scraps, coffee grounds and soap scum then stick to that coating, and the opening gets a little smaller every day.</p>
<p>That is why the clog shows up weeks later and not on the night of the dinner. On a much larger scale, the same thing produces the "fatbergs" that city crews pull out of sewers.</p>
<h2 id="hot-water">Hot water does not fix it</h2>
<p>Running the hot tap after pouring grease down the drain feels like it should help. It only carries the grease further along the pipe, where it hardens somewhere harder to reach.</p>
<h2 id="dispose">What to do with cooking grease</h2>
<ol><li>Let the grease cool in the pan.</li><li>Pour it into a container you can seal.</li><li>Wipe the pan with a paper towel before washing it.</li><li>Put the sealed container in the garbage, or take used cooking oil to a City drop-off depot.</li></ol>
<p>Cooking oil should never go down any drain, and that includes the toilet.</p>
<h2 id="slow">If the sink is already slow</h2>
<ul><li><strong>Try a plunger first.</strong> Leave a few inches of water in the sink and give it about ten firm pumps.</li>
<li><strong>Skip chemical drain cleaners.</strong> They can damage pipes and rarely clear a grease clog.</li>
<li><strong>Call a plumber if plunging fails.</strong> A drain snake clears the blockage, and hydro-jetting washes the grease off the pipe wall so it does not build straight back up.</li></ul>
<h2 id="insurance">A note on insurance</h2>
<p>Home insurance does not usually pay to clear a clog. Water damage from a resulting backup may be covered, depending on your policy, so it is worth checking the wording.</p>'''),
 dict(slug='plumbing-rough-in-explained-key-steps-and-what-to-expect', date='2026-09-24', cat='Renovation', img='rough-crew', read=5,
  title='Plumbing Rough-In Explained: Key Steps and What to Expect',
  seo_title='Plumbing Rough-In Explained: Steps & What to Expect',
  meta='What a plumbing rough-in is, when you need one and the five steps a plumber follows before walls and floors are closed.',
  excerpt='Before the tile and drywall go up, the pipes have to be exactly where the fixtures will sit. Here is how a rough-in works.',
  body='''
<p class="lead">A plumbing rough-in is the early part of the plumbing work, done before walls, floors and ceilings are finished. It is the stage nobody sees afterwards, and the one that decides how well everything works.</p>
<h2 id="what">What a rough-in includes</h2>
<ul><li>Hot and cold water supply lines</li><li>Drain and waste pipes</li><li>Vent piping</li><li>Connection points for sinks, toilets, showers and tubs</li><li>Connections for appliances such as dishwashers and washing machines</li></ul>
<h2 id="when">When you need one</h2>
<p>Rough-ins are part of every new build. They are also needed in a renovation whenever plumbing is being added or moved, such as a new basement bathroom, a relocated kitchen sink or a shower where a tub used to be. If the fixtures are staying exactly where they are, a rough-in may not be needed.</p>
<h2 id="steps">The five steps</h2>
<ol><li><strong>Review the layout.</strong> The plumber goes over the plans to confirm where each fixture will sit.</li>
<li><strong>Install the water supply lines.</strong> Hot and cold lines are run to each fixture location.</li>
<li><strong>Install drain, waste and vent lines.</strong> These carry waste water away and let the system drain properly.</li>
<li><strong>Prepare the connection points.</strong> Each fixture gets its stub-outs at the right height and spacing.</li>
<li><strong>Test and inspect.</strong> The system is checked for leaks and wrong connections before any finishing work begins.</li></ol>
<h2 id="expect">What you will see on site</h2>
<p>At this stage there are no finished fixtures, only exposed pipes and capped connection points. The plumber also has to work around the framers, electricians and HVAC installers, so some coordination between trades is normal. In a renovation, the new pipes are usually tied into the existing system.</p>
<h2 id="why-experience">Why experience matters</h2>
<p>An experienced plumber assesses the existing system, plans the pipe routes and spots problems early. That reduces the chance of opening a finished wall later. Some issues can be fixed after finishing, but reaching pipes behind tile or drywall is slow and costly.</p>'''),
]

# ---------------------------------------------------------------- service-area pages (areas the company lists, without their own office)
# Wording is deliberately general: it describes the kind of housing and the plumbing trouble that goes with it,
# and makes no promise about arrival times or job counts.
AREA_PAGES = [
 {'slug': 'plumber-toronto', 'name': 'Toronto', 'office': 'plumber-york', 'near': ['plumber-east-york', 'plumber-north-york', 'plumber-york'],
  'imgs': ['van-casa-loma', 'camera-monitor', 'drain-snaking'],
  'lede': 'Licensed plumbers for houses, semis, condos and shops across the old City of Toronto, sent from our head office on Caledonia Road.',
  'body': ['Much of central Toronto was built before the 1950s. Houses from that era often still have clay or cast-iron drains under the basement floor, and many streets are served by combined sewers that carry storm water and sewage in one pipe. In a heavy rain that combination is what pushes water back up floor drains.',
           'That is why most of our Toronto calls are about drains: a main line that backs up every few months, roots from a mature street tree, or a basement floor drain that gurgles when the washing machine empties. We start with a camera inspection so you can see the cause on screen, then clear it by snaking or hydro jetting and quote any repair before we begin.',
           'We also handle plumbing rough-ins for renovations and laneway suites, backflow prevention testing for commercial buildings, and emergency calls at any hour.'],
  'problems': ['Main drain backups in older homes', 'Tree roots in clay sewer laterals', 'Basement floor drains backing up in heavy rain', 'Slow kitchen and laundry drains', 'Backflow preventer testing for commercial buildings'],
  'faqs': [('Do you work in downtown Toronto and the older neighbourhoods?', 'Yes. We work across the old City of Toronto, including the west end, midtown and the east end. Crews are sent from our head office at 554 Caledonia Rd in York.'),
           ('My basement drain backs up when it rains. What should I do first?', 'Stop using water in the house and call a licensed plumber for a camera inspection. The camera shows whether the cause is a blockage in your own line, a collapsed pipe, or the city sewer surcharging. The fix is different for each, so it is worth finding out before paying for any repair.')]},
 {'slug': 'plumber-north-york', 'name': 'North York', 'office': 'plumber-york', 'near': ['plumber-toronto', 'plumber-vaughan', 'plumber-york'],
  'imgs': ['service-van', 'camera-tech', 'rough-manifold'],
  'lede': 'Drain, camera and emergency plumbing service for North York bungalows, rebuilt custom homes, condos and plazas.',
  'body': ['North York is a mix: post-war bungalows on wide lots, a steady stream of teardown-and-rebuild custom homes, and condo towers along Yonge and Sheppard. Each brings different plumbing work.',
           'In the older bungalows the usual trouble is the original drain: clay tile under the lawn, cast iron under the basement slab, and decades of roots and scale inside. In the new builds we do the plumbing rough-in and finishing, working with the builder from the underground drains to the final fixtures. For plazas and commercial units we clean grease-laden kitchen lines and test backflow preventers.',
           'Our head office on Caledonia Road is a short drive south-west of North York, and we answer the phone at any hour.'],
  'problems': ['Root-filled clay drains on older lots', 'Sewer backups in bungalow basements', 'Rough-in plumbing for custom home rebuilds', 'Restaurant and plaza kitchen drain cleaning', 'Burst and frozen pipes in winter'],
  'faqs': [('Do you do plumbing for custom home builds in North York?', 'Yes. We do complete rough-in and finishing plumbing for custom homes and major renovations, from the underground drains to fixture installation, and we coordinate with your builder and the city inspections.'),
           ('Can you inspect a drain before I buy a house in North York?', 'Yes. A camera inspection of the main drain shows roots, cracks, sags and old repairs before you commit. You get to see the footage, and we tell you plainly what we found.')]},
 {'slug': 'plumber-scarborough', 'name': 'Scarborough', 'office': 'plumber-york', 'near': ['plumber-east-york', 'plumber-toronto', 'plumber-markham'],
  'imgs': ['van-at-home', 'drain-machine', 'camera-monitor-roots'],
  'lede': 'Licensed plumbers for Scarborough homes and businesses: drain cleaning, camera inspections, hydro jetting and 24 hour emergencies.',
  'body': ['Large parts of Scarborough were built in the 1950s, 60s and 70s. The trees planted then are now full-grown, and their roots look for the joints in the clay sewer pipes laid at the same time. A drain that has worked for fifty years can start backing up every spring.',
           'We clear those lines with a drain machine or hydro jetting and then run a camera through, so you know whether the pipe is still sound or needs a repair. If it needs digging, we mark the exact spot and depth with a locator first, which keeps the excavation small.',
           'We also work in Scarborough plazas, restaurants and apartment buildings, where kitchen stacks and grease lines need regular cleaning.'],
  'problems': ['Tree roots in the main sewer line', 'Recurring basement drain backups', 'Clogged kitchen stacks in apartment buildings', 'Leaking or seized shut-off valves', 'Sump pump failures after storms'],
  'faqs': [('How do I know if tree roots are in my drain?', 'The usual signs are a drain that backs up again a few months after being cleared, gurgling from the basement floor drain, and toilets that flush slowly throughout the house. A camera inspection confirms it and shows how far along the pipe the roots are.'),
           ('Do you serve all of Scarborough?', 'Yes, from the Victoria Park side through to the eastern neighbourhoods. Crews are sent from our head office on Caledonia Road.')]},
 {'slug': 'plumber-east-york', 'name': 'East York', 'office': 'plumber-york', 'near': ['plumber-toronto', 'plumber-scarborough', 'plumber-north-york'],
  'imgs': ['kitchen-drain', 'drain-trap', 'camera-reel'],
  'lede': 'Plumbing and drain service for East York semis, bungalows and low-rise apartments, with licensed plumbers on call 24 hours.',
  'body': ['East York is tightly built: brick semis and small bungalows from the 1920s to the 1950s, many with finished basements and shared or mutual drives. Space is tight, so finding and fixing a drain problem without tearing up more than necessary matters here.',
           'We use a camera and an electronic locator to pin down a blockage or break to within a few inches before any floor or lawn is opened. Most calls end with a proper clearing by snake or hydro jet. Where a section of old clay or cast iron has failed, we show you the footage and give you a written price for the repair.',
           'Older East York homes can also have original galvanized water lines that restrict flow. If your water pressure has dropped over the years, we can check the lines and explain your options.'],
  'problems': ['Blocked main drains in older semis', 'Slow tub and kitchen drains', 'Low water pressure from aging supply lines', 'Leaks under kitchen and bathroom sinks', 'Basement floor drain backups'],
  'faqs': [('Can you fix a drain without digging up my whole basement?', 'Usually, yes. We locate the exact spot with a camera and locator first, so if the floor has to be opened it is one small section, not a trench across the room.'),
           ('Do you work in low-rise apartment buildings in East York?', 'Yes. We clear kitchen and laundry stacks, service common drains and handle after-hours emergencies for building owners and property managers.')]},
 {'slug': 'plumber-mimico', 'name': 'Mimico', 'office': 'plumber-etobicoke', 'near': ['plumber-etobicoke', 'plumber-toronto', 'plumber-mississauga'],
  'imgs': ['service-van-side', 'toilet-snaking', 'camera-tech-2'],
  'lede': 'Local plumbing and drain service for Mimico and the lakeshore, sent from our Etobicoke office.',
  'body': ['Mimico has some of the oldest housing in Etobicoke alongside new lakefront condo towers. The older streets have the drain problems that come with age and big trees; the towers bring calls for fixture repairs, unit shut-offs and clogged stacks.',
           'Because Mimico sits low and close to the lake, basements here are more exposed to water in a heavy storm. A working sump pump and a clear floor drain matter. We clear and inspect drains, and we will tell you honestly whether the line is fine or needs attention.',
           'Our Etobicoke office on Jeffcoat Drive covers Mimico and the neighbourhoods along the lakeshore.'],
  'problems': ['Main drain clogs in older homes', 'Basement water after heavy rain', 'Toilet and fixture clogs in condos', 'Root intrusion in sewer laterals', 'Leaking valves and supply lines'],
  'faqs': [('Which office serves Mimico?', 'Our Etobicoke office at 149 Jeffcoat Dr. The phone is answered 24 hours a day.'),
           ('Do you work in condo units?', 'Yes. We repair fixtures, clear unit drains and replace shut-off valves. For anything that touches the building’s shared pipes we coordinate with property management first.')]},
 {'slug': 'plumber-mississauga', 'name': 'Mississauga', 'office': 'plumber-etobicoke', 'near': ['plumber-etobicoke', 'plumber-brampton', 'plumber-mimico'],
  'imgs': ['service-truck', 'hydro-1', 'grease-interceptor'],
  'lede': 'Drain cleaning, hydro jetting, camera inspections and backflow testing for Mississauga homes, restaurants and commercial buildings.',
  'body': ['Mississauga ranges from 1960s and 70s subdivisions to newer estates, with a large commercial and industrial base. For homeowners our work is mostly drains and emergency repairs. For businesses it is often scheduled maintenance.',
           'Restaurants and food plants build up grease in their kitchen lines. Hydro jetting scours the full pipe wall instead of punching a hole through the blockage, so the line stays clear much longer. We also test backflow preventers, which commercial and industrial properties are generally required to have tested every year, and we give you the test report to submit.',
           'Mississauga is covered from our Etobicoke office, a short drive west along the 401 and QEW.'],
  'problems': ['Grease-clogged restaurant and commercial drains', 'Annual backflow preventer testing', 'Main sewer line blockages', 'Sump pump and basement drain problems', 'Emergency leaks and burst pipes'],
  'faqs': [('Do you test backflow preventers in Mississauga?', 'Yes. Our certified testers inspect and test backflow prevention devices for commercial, industrial and multi-residential properties and provide the test report you need for the region.'),
           ('How often should a restaurant have its drains hydro jetted?', 'It depends on the volume of cooking. Many busy kitchens need it every three to six months. After the first cleaning and camera check we can suggest a schedule based on what we saw in your lines.')]},
 {'slug': 'plumber-vaughan', 'name': 'Vaughan', 'office': 'plumber-york', 'near': ['plumber-woodbridge', 'plumber-north-york', 'plumber-king-city'],
  'imgs': ['rough-framing', 'rough-pex', 'service-van'],
  'lede': 'Plumbing rough-ins for custom homes, plus drain and emergency service, across Vaughan, Maple, Concord and Thornhill.',
  'body': ['Vaughan keeps building. New subdivisions, infill custom homes and commercial units mean a lot of our work here is new construction: underground drains, rough-in plumbing and finishing for builders and homeowners.',
           'Newer houses are not immune to drain trouble. Construction debris left in a line, a belly in a pipe from settling ground, or a sump pump that quits in a spring thaw are all common calls. A camera inspection finds the cause quickly, and for new homes the footage is useful if the builder’s warranty is still in force.',
           'We serve Vaughan from our head office on Caledonia Road, straight down Highway 400.'],
  'problems': ['Rough-in and finishing plumbing for new builds', 'Sump pump failures in spring', 'Drain bellies and construction debris in new lines', 'Basement bathroom rough-ins', 'Commercial unit plumbing and backflow testing'],
  'faqs': [('Do you do plumbing rough-ins for custom homes in Vaughan?', 'Yes. We handle the underground drains, the rough-in and the finishing stage, and schedule around your builder and the city inspections.'),
           ('My house is only a few years old. Why is the drain backing up?', 'In newer homes the cause is often debris left in the line during construction or a low spot where the ground settled. A camera inspection shows which, and the recording can support a warranty claim.')]},
 {'slug': 'plumber-woodbridge', 'name': 'Woodbridge', 'office': 'plumber-york', 'near': ['plumber-vaughan', 'plumber-brampton', 'plumber-king-city'],
  'imgs': ['rough-crew', 'rough-tub', 'camera-monitor'],
  'lede': 'Licensed plumbers for Woodbridge homes and custom builds: drains, camera inspections, rough-ins and 24 hour emergencies.',
  'body': ['Woodbridge has an older village core and decades of larger family homes around it, many with finished basements, second kitchens and extra bathrooms added over the years. More fixtures on one drain line means more can go wrong.',
           'We clear kitchen and basement drains, inspect main lines by camera, and rough in the plumbing for basement kitchens, bathrooms and additions so they pass inspection. For custom homes we take the plumbing from the underground stage through to the final fixtures.',
           'Woodbridge is covered from our head office on Caledonia Road.'],
  'problems': ['Second-kitchen and basement drain clogs', 'Rough-in for basement bathrooms and additions', 'Main drain backups', 'Sump pump replacement', 'Fixture leaks and running toilets'],
  'faqs': [('Can you add the plumbing for a basement kitchen or bathroom?', 'Yes. We rough in the drains, vents and water lines, arrange for inspection, and come back to install the fixtures when the room is finished.'),
           ('Do you charge extra to come to Woodbridge?', 'No. Pricing is the same across our service area: a $100 diagnosis fee, and an upfront quote you approve before any work starts.')]},
 {'slug': 'plumber-markham', 'name': 'Markham', 'office': 'plumber-york', 'near': ['plumber-scarborough', 'plumber-north-york', 'plumber-vaughan'],
  'imgs': ['van-at-home', 'sump', 'rough-walls'],
  'lede': 'Drain, sump pump and emergency plumbing service for Markham, Unionville and Thornhill homes and businesses.',
  'body': ['Most of Markham was built from the 1980s onward, so the pipes are plastic and the drains are younger than in the city. The calls are different too: sump pumps that fail in a storm, basement bathrooms that were roughed in badly, kitchen lines slowed by years of grease, and fixtures reaching the end of their life.',
           'In older pockets such as Unionville and Thornhill there are still clay drains and mature trees, with the root problems that go with them. Whatever the age of the house, we begin by finding the actual cause, usually with a camera, and we give you the price before we start.',
           'We also serve Markham’s plazas and restaurants with scheduled drain cleaning and backflow testing.'],
  'problems': ['Sump pump failure during storms', 'Kitchen drain grease buildup', 'Basement bathroom drain problems', 'Root intrusion in older Unionville and Thornhill homes', 'Commercial drain cleaning and backflow testing'],
  'faqs': [('Do you replace sump pumps in Markham?', 'Yes. We test the pump, the float and the discharge line, and replace the pump if it has failed. If the pit keeps filling we check where the water is coming from.'),
           ('Are you available at night in Markham?', 'Yes, 24 hours a day including holidays. After-hours calls carry a $250 fee that is quoted before we head out.')]},
 {'slug': 'plumber-king-city', 'name': 'King City', 'office': 'plumber-york', 'near': ['plumber-vaughan', 'plumber-woodbridge', 'plumber-north-york'],
  'imgs': ['rough-framing-2', 'rough-tankless', 'service-truck'],
  'lede': 'Plumbing for custom homes and estate properties in King City and King Township, from underground drains to final fixtures.',
  'body': ['King City is custom-home country. Large houses on large lots mean long drain and water runs, several mechanical zones, and plumbing that has to be planned properly at the rough-in stage because it is expensive to change later.',
           'We work with builders and owners on new construction and major renovations: underground drains, rough-in, and finishing. On existing homes we clear and inspect drains by camera and handle emergency repairs.',
           'We serve King City from our head office on Caledonia Road, up Highway 400.'],
  'problems': ['Custom home rough-in and finishing', 'Long-run drain inspections by camera', 'Renovation and addition plumbing', 'Sump and basement drainage problems', 'Emergency leaks and burst pipes'],
  'faqs': [('Do you take on large custom home projects in King?', 'Yes. Custom homes are a core part of our work. We plan the plumbing with your builder at the rough-in stage and stay with the project through inspections to the final fixtures.'),
           ('How far north do you travel?', 'We serve King City and the surrounding parts of King Township. If you are further out, call us and we will tell you honestly whether we can take the job.')]},
]
