# -*- coding: utf-8 -*-
# 301 map: every address of the old WordPress site -> the closest page of the new site.
S = '/services/'
DRAIN, CAM, HYDRO, ROUGH, EMERG = S+'drain-snaking-repairs/', S+'drain-camera-inspection-service/', S+'hydro-jetting-service/', S+'plumbing-rough-ins/', S+'emergency-plumber/'
PAGES = {
 'thank-you': '/contact/', 'faqs': S, 'entity': '/about-us/', 'service-cities': '/service-areas/',
 'privacy-policy': '/about-us/', 'privacy-policy-2': '/about-us/',
 'etobicoke': '/plumber-etobicoke/', 'brampton': '/plumber-brampton/', 'york': '/plumber-york/',
 'basement-flooding-rebates-gta': '/toronto-basement-flooding-subsidy-2026/',
 'shut-off-outdoor-taps-before-first-frost-gta': '/blogs/',
 'sewage-smell-house': CAM, 'sewer-backup-basement': EMERG, 'pipe-burst-in-wall': EMERG, 'frozen-pipes': EMERG,
 'toilet-keeps-running': S, 'no-hot-water': S, 'water-heater-leaking': EMERG, 'low-water-pressure': S,
 'high-water-bill': S, 'water-stain-on-ceiling': EMERG, 'sump-pump-runs-constantly': S,
}
for p in ['toilet-clogged-wont-flush','shower-drain-clogged','bathroom-sink-not-draining','kitchen-sink-backing-up',
          'basement-floor-drain-backing-up','multiple-drains-clogged','gurgling-drains','washing-machine-backing-up','bathtub-draining-slow']:
    PAGES[p] = DRAIN
for a, t in {'north-york':'/plumber-north-york/','willowdale':'/plumber-north-york/','scarborough':'/plumber-scarborough/',
             'east-york':'/plumber-east-york/','etobicoke':'/plumber-etobicoke/','mimico':'/plumber-mimico/','york':'/plumber-york/',
             'old-toronto':EMERG,'the-annex':EMERG,'roncesvalles':EMERG,'leaside':EMERG,'the-beaches':EMERG,'high-park':EMERG,
             'lawrence-park':EMERG,'don-mills':EMERG,'danforth':EMERG}.items():
    PAGES['emergency-plumber-'+a] = t
POSTS = '''what-is-hydro-jetting-and-when-it-is-required
24-7-emergency-plumbing-service-that-we-provide-in-canada
six-ways-in-which-plumbers-use-the-camera-inspection-technology
preventing-the-clog-comeback-maintenance-tips-after-drain-snaking
renovating-your-home-why-hydro-jetting-is-perfect-for-new-drain-cleaning
the-multifaceted-benefits-of-hydro-jetting-your-drains
planning-and-executing-tips-on-plumbing-rough-ins-in-renovation-projects
pouring-care-into-plumbing-installations-to-shield-your-home-from-damages
what-to-expect-from-an-emergency-plumber-or-plumbing-service
why-water-heater-installation-is-more-advantageous-in-canada
the-cost-of-professional-drain-snaking-what-to-expect
emergency-plumbing-checklist-what-every-canadian-homeowner-should-know
best-drain-cleaning-solutions-for-toronto-residents-professional-help
hydro-jetting-vs-chemical-drain-cleaners-why-water-pressure-wins-every-time
how-often-should-you-snake-your-drains
does-hydro-jetting-work-on-all-types-of-clogs-heres-what-you-should-know
how-to-get-an-emergency-plumber-in-your-area
the-role-of-advanced-technology-in-plumbing-services-in-etobicoke
game-of-pipes-do-you-know-your-plumbing-system
before-and-after-hydro-jetting-real-life-stories-and-results
how-etobicoke-plumbers-handle-basement-flooding-issues
eco-friendly-benefits-of-hydro-jetting-is-it-the-green-choice
real-life-examples-of-drain-clogging-and-how-professionals-fixed-them-with-drain-snaking
best-plumbing-upgrades-for-older-toronto-homes
hydro-jetting-myth-or-fact
the-ultimate-seasonal-plumbing-checklist-for-etobicoke-homes
what-does-an-emergency-plumber-do-a-complete-guide
top-plumbing-services-offered-by-plumbers-in-toronto
hydro-jetting-for-new-homeowners
renovating-in-etobicoke-plumbing-code-updates-not-to-forget
clearing-the-clog-is-drain-snaking-effective-in-canada
finding-reliable-plumbing-services-in-toronto-what-you-need-to-know
looking-for-an-emergency-plumber-read-this-first
why-our-emergency-plumber-services-stand-out-in-york
emergency-plumber-in-etobicoke-licensed-experts-you-can-trust
expert-tips-to-handle-plumbing-emergencies-in-toronto-homes
5-reasons-why-reliable-source-plumbing-is-the-best-plumbing-company-in-canada
clogged-drains-again-this-time-choose-an-expert-drain-snaking-service
the-power-of-drain-camera-inspections-quality-control-safety-and-maintenance
winter-proof-your-pipes-with-hydrojetting
professional-drain-cleaning-in-etobicoke-you-can-count-on
the-hidden-benefits-of-professional-drain-cleaning
complete-plumbing-rough-in-guide-for-basement-finishing
how-to-maintain-your-drains-between-professional-drain-snaking-services
drain-camera-inspection-avoid-costly-repairs-in-canada
spring-plumbing-checklist-why-hydrojet-plumbing-should-be-your-first-step
why-toronto-homes-experience-clogged-drains-and-how-drain-snaking-helps
how-hydro-jetting-removes-grease-sludge-and-tree-roots-from-sewer-lines
what-is-plumbing-rough-in-and-how-long-does-it-take-to-complete
why-a-camera-drain-inspection-is-essential-before-starting-a-basement-renovation
new-plumbing-installations-that-help-reduce-water-bills-in-canada
new-kitchen-plumbing-installations-that-improve-functionality-and-increase-home-value
plumbing-rough-ins-services-in-toronto-what-homeowners-should-know
smelly-drain-in-summer-how-drain-snaking-can-help
emergency-plumber-brampton-24-7-plumbing-services
complete-guide-to-new-plumbing-installation-in-bathroom-renovations
sewer-camera-inspection-before-buying-a-home-how-it-helps-plan-repairs
choosing-a-reliable-drain-contractor-for-plumbing-repairs-in-toronto
from-leaks-to-installation-all-plumbing-services-in-toronto
how-to-protect-your-pipes-during-cold-weather'''.split()
SPECIAL = {'emergency-plumber-brampton-24-7-plumbing-services': '/plumber-brampton/',
           'emergency-plumber-in-etobicoke-licensed-experts-you-can-trust': '/plumber-etobicoke/',
           'why-our-emergency-plumber-services-stand-out-in-york': '/plumber-york/',
           'how-etobicoke-plumbers-handle-basement-flooding-issues': '/plumber-etobicoke/',
           'top-plumbing-services-offered-by-plumbers-in-toronto': '/plumber-toronto/',
           'finding-reliable-plumbing-services-in-toronto-what-you-need-to-know': '/plumber-toronto/',
           'from-leaks-to-installation-all-plumbing-services-in-toronto': '/plumber-toronto/',
           'best-plumbing-upgrades-for-older-toronto-homes': '/plumber-toronto/'}
def post_target(s):
    if s in SPECIAL: return SPECIAL[s]
    for k, t in (('hydro', HYDRO), ('camera', CAM), ('rough', ROUGH), ('installation', ROUGH), ('emergenc', EMERG),
                 ('snak', DRAIN), ('clog', DRAIN), ('drain', DRAIN)):
        if k in s: return t
    return '/blogs/'
def rules(existing):
    out = []
    m = dict(PAGES); m.update({p: post_target(p) for p in POSTS})
    for old, new in sorted(m.items()):
        assert old not in existing, old
        out.append(f'RewriteRule ^{old}/?$ {new} [R=301,L]')
    out.append('RewriteRule ^services/(drain-snaking-repairs|hydro-jetting-service|plumbing-rough-ins)/(brampton|etobicoke|toronto|york)/?$ /services/$1/ [R=301,L]')
    out.append('RewriteRule ^(category|tag|author)/ /blogs/ [R=301,L]')
    out.append('RewriteRule ^(feed|comments/feed)/?$ /blogs/ [R=301,L]')
    out.append('RewriteRule ^(wp-admin|wp-content|wp-includes|wp-json|wp-login\\.php|xmlrpc\\.php) - [G,L]')
    out.append('RewriteRule ^(post|page|elementor-hf)-sitemap\\.xml$ /sitemap.xml [R=301,L]')
    return '\n'.join(out), m
