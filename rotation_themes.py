"""Editable research baskets, not exhaustive industry classifications or ETF holdings.
Theme sources ground categories; membership is an analyst-curated starter mapping.
ETFs are separate context proxies and are never mixed into stock breadth.
"""
AI='https://www.globalxetfs.com/articles/a-thematic-playbook-to-invest-in-the-ai-ecosystem/'
OPTICS='https://www.vaneck.com/us/en/blogs/natural-resources/scaling-ai-data-centers-through-optical-networking/'
METALS='https://sprottetfs.com/critical-materials/'
SECTORS='https://www.ssga.com/us/en/intermediary/resources/sector-tracker'

def theme(name,group,symbols,context,source,proxy=''):
    return dict(name=name,group=group,symbols=symbols.split(),context=context,source=source,proxy=proxy,reviewed='2026-09-08')

THEMES=[
 theme('AI compute & custom silicon','AI infrastructure','NVDA AMD AVGO MRVL TSM ARM','Accelerators, custom silicon and chip manufacturing. Watch hyperscaler spending and inference demand.',AI,'SMH'),
 theme('Memory & storage','AI infrastructure','MU SNDK WDC STX RMBS','Memory and storage have different pricing and capacity cycles from processors. Not every member is an HBM supplier.',AI),
 theme('Optics & photonics','AI infrastructure','COHR LITE AAOI CIEN FN GLW','Optical components, fiber and systems connecting high-bandwidth AI clusters.',OPTICS),
 theme('Networking & connectivity','AI infrastructure','ANET CRDO ALAB CSCO MRVL','Switching, interconnects and connectivity silicon; overlaps with compute and optics are intentional.',OPTICS),
 theme('Chip equipment & testing','AI infrastructure','AMAT LRCX KLAC ASML TER AEHR ONTO FORM','Equipment, metrology and test exposure tracks manufacturing investment and packaging complexity.',AI,'SOXX'),
 theme('Power semiconductors','AI infrastructure','MPWR VICR NVTS ON POWI AOSL','Power delivery and conversion; monitor design wins and commercialization, not only AI labels.',AI),
 theme('Servers & electronics manufacturing','AI infrastructure','DELL HPE SMCI CLS FLEX JBL','Server assembly and electronics manufacturing; margins and order conversion matter.',AI),
 theme('Neocloud & AI hosting','AI infrastructure','NBIS CRWV IREN APLD','GPU cloud and hosting operators with different business models, financing needs and customer concentration.', 'https://iren.com/solutions/gpu-cloud/ai-cloud'),
 theme('Data center cooling & electrical','Power & energy','VRT MOD ETN NVT TT AAON','Cooling, power distribution and building systems supporting dense data centers.',AI),
 theme('Grid & electrification','Power & energy','GEV PWR ETN HUBB MYRG EME','Grid equipment and construction; follow order books, permitting and capacity delivery.',AI),
 theme('Power generation','Power & energy','CEG VST NRG TLN NEE','Electricity generation and utilities; power-price exposure differs from equipment suppliers.',AI,'XLU'),
 theme('Nuclear technology','Power & energy','BWXT LEU SMR OKLO NNE','Nuclear services, fuel enrichment and reactor developers. Development-stage names differ substantially from operating businesses.','https://www.vaneck.com/uk/en/investments/nuclear-etf/','NLR'),
 theme('Uranium miners','Materials','CCJ UEC UUUU DNN NXE UROY','Uranium extraction, development and royalties; fuel-cycle exposure kept separate from reactor technology.',METALS,'URNM'),
 theme('Battery storage','Power & energy','FLNC EOSE GWH STEM TSLA','Storage systems, technology and integrators; mixed-exposure research basket, not lithium miners.','https://www.globalxetfs.com/articles/the-next-big-theme-july-2025/'),
 theme('Solar','Power & energy','FSLR ENPH SEDG NXT ARRY CSIQ JKS','Solar modules, inverters and trackers; separate from storage and grid investment.',AI,'TAN'),
 theme('Hydrogen & fuel cells','Power & energy','BE PLUG FCEL BLDP','Fuel cells and hydrogen-related businesses. Technology, profitability and funding profiles vary.',AI),
 theme('Oil & gas producers','Power & energy','XOM CVX COP EOG OXY DVN FANG','Commodity-sensitive exploration and production plus integrated majors.',SECTORS,'XLE'),
 theme('Oilfield services','Power & energy','SLB HAL BKR NOV FTI','Drilling, services and equipment respond to producer capital spending.',SECTORS,'OIH'),
 theme('Gold miners','Materials','NEM AEM B AU KGC HMY','Operating leverage to gold prices with company-specific cost and jurisdiction exposure.',METALS,'GDX'),
 theme('Silver miners','Materials','PAAS AG HL CDE EXK FSM','Silver-focused miners, including companies with meaningful other-metal production.',METALS,'SIL'),
 theme('Copper miners','Materials','FCX SCCO HBM ERO TGB','Copper production and development linked to grids, industry and supply constraints.',METALS,'COPX'),
 theme('Rare earths & strategic minerals','Materials','MP UUUU USAR UAMY NB','Mixed strategic-minerals basket; not all members mine rare earth elements.',METALS,'REMX'),
 theme('Lithium','Materials','ALB SQM LAC SGML ELVR','Lithium supply, pricing and project financing; distinct from storage deployment.','https://www.globalxetfs.com/funds/lit/','LIT'),
 theme('Cloud & enterprise software','Digital platforms','CRM NOW SNOW DDOG NET MDB GTLB DOCN DOCU PATH TWLO','Cloud platforms and enterprise applications; watch growth, retention and cash conversion.','https://www.globalxetfs.com/funds/clou/','CLOU'),
 theme('Cybersecurity','Digital platforms','CRWD PANW ZS FTNT OKTA S TENB QLYS','Security software and network protection.','https://www.globalxetfs.com/funds/bug/','BUG'),
 theme('Adtech & digital advertising','Digital platforms','APP TTD MGNI PUBM GOOGL META PINS','Advertising platforms and infrastructure; mixed pure-play and large-platform exposure.',SECTORS),
 theme('Fintech & payments','Digital platforms','HOOD SOFI AFRM PYPL XYZ UPST V MA','Digital finance, lending, brokerage and payment networks.','https://www.globalxetfs.com/funds/finx/','FINX'),
 theme('Crypto-linked equities','Digital platforms','COIN MSTR MARA RIOT CLSK HUT','Exchange, treasury and mining exposure; these equities have different bitcoin sensitivities.',SECTORS),
 theme('Space & satellites','Frontier & defense','RKLB ASTS PL RDW BKSY IRDM VSAT LUNR','Launch, satellites, communications and space infrastructure.','https://www.globalxetfs.com/articles/introducing-orbx-the-case-for-space-tech/','ORBX'),
 theme('Defense & aerospace','Frontier & defense','LMT NOC RTX GD HII LHX KTOS AVAV','Defense platforms and systems; procurement timing differs from commercial aerospace.','https://www.globalxetfs.com/articles/the-next-big-theme-august-2026/','ITA'),
 theme('Drones & autonomy','Frontier & defense','AVAV KTOS RCAT AMPX DPRO UMAC','Uncrewed systems and enabling components; speculative smaller names remain subject to liquidity filters.','https://www.globalxetfs.com/articles/the-next-big-theme-august-2026/'),
 theme('Quantum computing','Frontier & defense','IONQ RGTI QBTS QUBT ARQQ','Early-stage computing and quantum-related security; mixed exposure and substantial commercialization uncertainty.',AI),
 theme('Robotics & automation','Frontier & defense','SYM TER ROK ISRG AMBA OUST','Industrial, warehouse and surgical automation plus enabling sensors.','https://www.globalxetfs.com/funds/botz/','BOTZ'),
 theme('Biotech','Healthcare','VRTX REGN GILD AMGN ALNY INSM SRPT','Drug development and commercial biotech; clinical and regulatory events can dominate returns.',SECTORS,'XBI'),
 theme('Healthcare technology','Healthcare','DOCS HIMS TEM VEEV RXRX','Healthcare software, delivery and data; exploratory basket with different business models.',SECTORS),
 theme('Banks','Cyclicals & consumer','JPM BAC C WFC GS MS','Large banks and capital-markets exposure; compare against credit conditions and the yield curve.',SECTORS,'KBE'),
 theme('Regional banks','Cyclicals & consumer','FITB KEY RF HBAN MTB ZION','Regional lenders; interest margins, deposit costs and credit quality.',SECTORS,'KRE'),
 theme('Homebuilders','Cyclicals & consumer','DHI LEN PHM TOL KBH MTH','Housing construction sensitive to mortgage rates and affordability.',SECTORS,'XHB'),
 theme('Travel & leisure','Cyclicals & consumer','BKNG EXPE MAR HLT RCL CCL DAL UAL','Travel platforms, hotels, cruise operators and airlines; compare subsectors before choosing a leader.',SECTORS),
 theme('Retail & restaurants','Cyclicals & consumer','WMT COST TJX ROST CAVA CMG WING SBUX','Consumption exposure spanning value retail and restaurants.',SECTORS,'XRT'),
]
SECTOR_PROXIES={'Technology':'XLK','Financials':'XLF','Healthcare':'XLV','Consumer discretionary':'XLY','Consumer staples':'XLP','Industrials':'XLI','Energy':'XLE','Materials':'XLB','Utilities':'XLU','Real estate':'XLRE','Communication services':'XLC'}
THEMES += [
 theme('Natural gas','Power & energy','EQT RRC AR CTRA LNG','Natural gas production and LNG exports; business mix and regional pricing differ.',SECTORS),
 theme('Pipelines & midstream','Power & energy','WMB KMI OKE TRGP ET EPD','Energy transport and processing; fee-based exposure differs from commodity production.',SECTORS,'AMLP'),
 theme('Refiners','Power & energy','VLO MPC PSX PBF DINO','Refining margins and utilization rather than crude prices alone.',SECTORS,'CRAK'),
 theme('Coal','Power & energy','BTU HCC AMR CNR SXC','Thermal and metallurgical coal have different demand drivers; validate active listings.',SECTORS),
 theme('Steel & aluminum','Materials','NUE STLD CMC CLF AA CENX','Metals production exposed to industrial demand, energy costs and trade policy.',SECTORS,'SLX'),
 theme('Fertilizers & crop inputs','Materials','CF MOS NTR ICL FMC','Crop economics, nutrient prices, natural gas feedstock and farm spending.',SECTORS,'MOO'),
 theme('Agriculture & food supply','Materials','ADM BG INGR ANDE CALM','Processing, distribution and food production; not direct commodity futures exposure.',SECTORS),
 theme('Chemicals','Materials','DOW LYB DD EMN HUN CE','Industrial chemicals; inventory cycles, feedstock costs and end-market demand.',SECTORS),
 theme('Building materials','Cyclicals & consumer','VMC MLM CRH EXP CX','Aggregates, cement and materials for construction and infrastructure.',SECTORS),
 theme('Engineering & construction','Cyclicals & consumer','FIX EME FLR J ACM MTZ DY','Infrastructure, engineering and specialty contractors; verify ticker changes.',SECTORS,'PAVE'),
 theme('Machinery & equipment','Cyclicals & consumer','CAT DE CNH AGCO PCAR CMI','Industrial, farm and heavy equipment capital expenditure.',SECTORS),
 theme('Railroads & logistics','Transport','UNP CSX NSC CP CNI JBHT XPO ODFL','Freight volumes, pricing and industrial activity.',SECTORS,'IYT'),
 theme('Ocean shipping','Transport','ZIM MATX DAC GSL SBLK GOGL','Container and dry-bulk shipping are distinct rate cycles inside this basket.',SECTORS),
 theme('Tankers','Transport','STNG FRO DHT TNK INSW','Oil/product transport, fleet supply and route length.',SECTORS),
 theme('Airlines','Transport','DAL UAL AAL LUV ALK JBLU','Passenger demand, jet fuel costs, capacity discipline and labor costs.',SECTORS,'JETS'),
 theme('Cruises','Transport','RCL CCL NCLH','Cruise bookings, pricing, fuel and financing costs; concentrated three-stock basket.',SECTORS),
 theme('Autos & EVs','Cyclicals & consumer','TSLA GM F RIVN LCID TM HMC','Vehicle demand and EV adoption; not a pure-play electric vehicle index.',SECTORS,'DRIV'),
 theme('Auto parts & dealers','Cyclicals & consumer','ORLY AZO AAP AN PAG LAD','Vehicle maintenance, parts retail and dealership economics.',SECTORS),
 theme('Luxury & discretionary brands','Cyclicals & consumer','RACE TPR RL NKE LULU DECK ONON','Premium consumption and brand demand, including athletic apparel.',SECTORS),
 theme('E-commerce','Digital platforms','AMZN MELI SE SHOP EBAY ETSY BABA JD','Online commerce and merchant platforms across different regions.',SECTORS),
 theme('Gaming & entertainment','Digital platforms','RBLX TTWO NFLX DIS WBD','Games, streaming and entertainment; release cycles and subscriber trends.',SECTORS),
 theme('Food & beverages','Defensives','KO PEP MNST KDP MDLZ GIS KHC HSY','Staples brands with pricing, input-cost and volume drivers.',SECTORS,'XLP'),
 theme('Household & personal care','Defensives','PG CL KMB CHD CLX EL','Recurring household demand, brand strength and input costs.',SECTORS),
 theme('Discount retailers','Defensives','WMT COST DG DLTR BJ TJX','Value consumption and trade-down behavior; operating results vary.',SECTORS),
 theme('Water & waste','Defensives','AWK WTRG XYL PNR WM RSG CWST','Water infrastructure and waste services; a mixed defensive-services basket.',SECTORS,'PHO'),
 theme('Regulated utilities','Defensives','DUK SO AEP D XEL WEC ED','Regulated power delivery, allowed returns, financing and load growth.',SECTORS,'XLU'),
 theme('Telecom','Defensives','T VZ TMUS CMCSA CHTR','Connectivity subscriptions and broadband infrastructure.',SECTORS),
 theme('Tobacco','Defensives','PM MO BTI UVV','Pricing, volume and product transitions; included for market context.',SECTORS),
 theme('Insurance','Financials','PGR TRV ALL CB HIG WRB MET PRU','Property/casualty and life insurers; underwriting and investment returns.',SECTORS,'KIE'),
 theme('Exchanges & brokers','Financials','CME ICE NDAQ CBOE IBKR SCHW','Trading volumes, market infrastructure and brokerage asset flows.',SECTORS,'IAI'),
 theme('Asset managers & alternatives','Financials','BLK BX KKR APO ARES TROW','Assets under management, fundraising, realizations and performance fees.',SECTORS),
 theme('Mortgage & housing finance','Financials','RKT UWMC PFSI NLY AGNC','Originators, servicers and mortgage REITs carry different rate risks.',SECTORS),
 theme('Data center & tower REITs','Real estate','EQIX DLR AMT CCI SBAC','Digital property and tower landlords; distinct from GPU cloud operators.',AI,'SRVR'),
 theme('Industrial & logistics REITs','Real estate','PLD STAG REXR EGP FR','Warehouse demand, occupancy and funding costs.',SECTORS,'VNQ'),
 theme('Residential REITs','Real estate','AVB EQR ESS MAA INVH AMH','Apartment and single-family rental supply, rents and financing.',SECTORS),
 theme('Retail & net lease REITs','Real estate','O ADC NNN FRT KIM SPG','Retail property and lease cash flows; rate sensitivity.',SECTORS),
 theme('Healthcare REITs','Real estate','WELL VTR DOC OHI SBRA','Senior housing and medical property; occupancy and operator health.',SECTORS),
 theme('Large pharma','Healthcare','LLY NVO MRK PFE BMY ABBV JNJ AZN','Commercial medicines, pipeline development and patent cycles.',SECTORS,'IHE'),
 theme('Obesity & metabolic medicine','Healthcare','LLY NVO VKTX GPCR ALT AMGN','Commercial and investigational metabolic treatments; clinical events can dominate.',SECTORS),
 theme('Medical devices','Healthcare','ISRG BSX SYK MDT ABT EW PODD DXCM','Procedure volumes, innovation and reimbursement.',SECTORS,'IHI'),
 theme('Life science tools','Healthcare','TMO DHR A WAT BRKR TECH','Lab equipment and research spending, with biopharma funding sensitivity.',SECTORS),
 theme('Managed care & providers','Healthcare','UNH ELV CI CVS HUM HCA THC UHS','Insurers and providers have different exposure to utilization and reimbursement.',SECTORS,'IHF'),
 theme('China internet ADRs','International baskets','BABA JD PDD BIDU BILI TME BZUN','US-listed China internet exposure; geography basket, not a single industry.',SECTORS,'KWEB'),
 theme('Latin America ADRs','International baskets','MELI NU STNE PAGS XP VALE PBR ITUB','Regional financial, consumer and commodity exposure; geography basket.',SECTORS,'ILF'),
 theme('India ADRs','International baskets','INFY WIT HDB IBN RDY SIFY','US-listed Indian companies; incomplete representation of the domestic market.',SECTORS,'INDA'),
]
THEMES += [
 theme('Cannabis','Cyclicals & consumer','TLRY CGC SNDL CRON OGI','Listed cannabis companies; policy, capital access and dilution are major drivers. US exchange-listed basket is not representative of US multi-state operators.','https://advisorshares.com/etfs/msos/'),
 theme('Gaming & sports betting','Cyclicals & consumer','DKNG FLUT MGM CZR PENN BYD','Sports betting and casinos; regulation, customer acquisition costs and discretionary spending.','https://www.roundhillinvestments.com/etf/betz/','BETZ'),
 theme('Wind & energy services','Power & energy','GEV BWEN AMRC','Wind equipment and enabling energy services; mixed exposure and small-basket concentration.','https://www.ftportfolios.com/retail/etf/etfsummary.aspx?Ticker=FAN','FAN'),
 theme('Precious metal royalties','Materials','FNV WPM RGLD OR','Royalty and streaming contracts have different capital intensity from operating mines.',METALS,'GOAU'),
 theme('Packaging & forest products','Materials','IP PKG GPK SON CLW LPX WY','Packaging demand, pulp/paper pricing and wood products; housing and consumption cycles.',SECTORS),
]


# V7.4 additive catalog. The complete pre-update basket list is retained for
# traceability and backwards comparison. In production use the refined catalog.
from copy import deepcopy
ORIGINAL_THEMES = deepcopy(THEMES)

# Split unlike businesses rather than counting a parent and its new child as
# separate evidence. Unrelated sector/theme intersections remain intentional.
REPLACEMENTS = {
    'Managed care & providers': {
        'name': 'Managed care insurers',
        'symbols': ['UNH','ELV','CI','CVS','HUM'],
        'context': 'Managed care and health benefits; excludes hospital operators, which have distinct reimbursement economics.'
    },
    'Biotech': {
        'symbols': ['REGN','GILD','AMGN','ALNY','INSM','SRPT'],
        'context': 'Biotechnology development and biologics; specialty therapeutics are tracked in a distinct child basket.'
    },
    'Nuclear technology': {
        'symbols': ['BWXT','SMR','OKLO','NNE'],
        'context': 'Nuclear technology and services excluding fuel enrichment, now a separate research basket.'
    },
}
for _t in THEMES:
    if _t['name'] in REPLACEMENTS:
        _t.update(REPLACEMENTS[_t['name']])
        _t['reviewed']='2026-10-31'

NEW_THEMES = [
 theme('Pharmaceutical distributors','Healthcare','MCK CAH COR','Drug wholesale distribution and specialty logistics; distinguish from drug manufacturers.',SECTORS),
 theme('Hospitals & acute care','Healthcare','HCA THC UHS','Hospital operators, payer mix, procedure growth and reimbursement trends.',SECTORS),
 theme('Contract research organizations','Healthcare','IQV MEDP ICLR CRL','Clinical trial outsourcing and research services; contract cycles differ from biotech drug developers.',SECTORS),
 theme('Diagnostics & testing','Healthcare','DGX LH EXAS GH','Laboratory diagnostics and specialty testing; mixed reimbursement and technology exposure.',SECTORS),
 theme('Grocery & specialty food retail','Defensives','KR ACI SFM IMKTA','Grocery operators and fresh-food retailers; lower-discretionary demand, differentiated margins.',SECTORS),
 theme('Foodservice distribution','Defensives','SYY USFD PFGC','Foodservice distributors; restaurant demand and cost inflation affect returns.',SECTORS),
 theme('Insurance brokers','Financials','BRO AJG AON MMC','Commercial and specialty insurance brokerage; distinct from insurance underwriting exposure.',SECTORS),
 theme('LNG exporters & shipping','Power & energy','LNG EE GLNG NEXT','LNG liquefaction, marine shipping and export projects; different project and financing risks.',SECTORS),
 theme('Specialty therapeutics','Healthcare','VRTX UTHR INCY JAZZ','Commercial specialty therapies; patent, pipeline and regulatory risk.',SECTORS),
 theme('Nuclear fuel & enrichment','Power & energy','LEU UUUU ASPI','Nuclear enrichment and fuel-cycle exposure; UUUU also operates in uranium and critical minerals.',METALS),
]
for _t in NEW_THEMES: _t['reviewed']='2026-10-31'
THEMES.extend(NEW_THEMES)
THEME_ALIASES={'Managed care & providers':'Managed care insurers'}

# Preserve the complete predecessor, including the original source for every basket.
V74_THEMES = deepcopy(THEMES)
BETA_EFFECTIVE_DATE = '2026-12-03'
BETA_THEMES = [
 theme('AI ecosystem','AI infrastructure','NVDA AVGO TSM ANET MSFT GOOGL AMZN META ORCL CRWV VRT ETN','Cross-layer basket spanning silicon, networking, platforms, hosting and facility equipment.',AI),
 theme('Google TPU ecosystem','AI infrastructure','AVGO GOOGL','Broadcom supplies custom TPUs and Alphabet is the platform operator. Concentrated two-company watchlist.', 'https://investors.broadcom.com/static-files/c906d370-921b-4bc2-bb7b-57877dfcf1ae'),
 theme('NVIDIA AI systems partners','AI infrastructure','DELL HPE SMCI CSCO','Public OEMs with NVIDIA AI factory offerings. Partnership exposure spans servers, networking and integration.', 'https://docs.nvidia.com/ai-enterprise/ai-factory/ecosystem-integrations/oem-ai-factory-offerings'),
 theme('AI data center power chain','Power & energy','CEG VST TLN GEV ETN VRT PWR','Power generation, electrical equipment and buildout. Revenue exposure to AI varies across members.', 'https://nvidianews.nvidia.com/news/nvidia-partners-ai-infrastructure-america'),
 theme('Foundries & advanced packaging','AI infrastructure','TSM UMC GFS AMKR ASX','Contract fabrication, packaging and testing. Technology and geographic exposure differ by operator.',AI),
 theme('Chip design tools & IP','AI infrastructure','CDNS SNPS ARM','Electronic design automation and licensable chip architecture. Tracks design activity across silicon markets.',AI),
 theme('Cloud data & observability','Digital platforms','SNOW DDOG MDB ESTC DT','Data platforms, search and observability with usage and subscription exposure. Overlaps broader enterprise cloud.', 'https://www.globalxetfs.com/funds/clou/'),
 theme('Identity & zero trust','Digital platforms','OKTA ZS PANW NET','Identity, secure access and network security exposure. Diversified vendors share the basket with focused specialists.', 'https://www.globalxetfs.com/funds/bug/'),
 theme('Warehouse automation','Frontier & defense','SYM TER HON ZBRA ROK','Warehouse systems, industrial automation, and tracking equipment. Exposure varies across diversified members.', 'https://www.globalxetfs.com/funds/botz/'),
 theme('Electric air taxi developers','Transport','JOBY ACHR EVTL','Electric vertical takeoff developers. Certification, funding and commercialization can dominate returns.', 'https://www.faa.gov/aam'),
 theme('Cell & gene therapy','Healthcare','CRSP NTLA BEAM EDIT','Gene editing and gene therapy development. Clinical and funding events can dominate the basket.',SECTORS),
 theme('Rare earth processing & magnets','Materials','MP USAR UUUU','Rare earth separation and related magnet supply-chain exposure, including development-stage projects.',METALS),
]
for _t in BETA_THEMES:
    _t.update(reviewed=BETA_EFFECTIVE_DATE, effective_from=BETA_EFFECTIVE_DATE)
THEMES.extend(BETA_THEMES)
THEME_CATALOG_VERSION = 'beta-2026-12-03'


def themes_as_of(themes, session):
    """Filter dated additions by observation session; the archived catalog stays intact."""
    return [t for t in themes if t.get('effective_from', '') <= str(session)]
