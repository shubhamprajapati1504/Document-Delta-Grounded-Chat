"""Generate a 3-page synthetic engineering specification revision pair."""
from pathlib import Path
import fitz

OUT = Path('data/samples/rich')
BASE = [
    ('01 — Process Design Basis', [
        'PROJECT: North Process Water Upgrade    DOCUMENT: PWS-100-SPEC',
        'REVISION A — ISSUED FOR DESIGN REVIEW',
        '1. Purpose',
        'This specification defines the process and mechanical requirements for the process-water pump package serving Area 100.',
        'The package shall transfer filtered utility water from TK-101 to the distribution header at a nominal rate of 120 m3/h.',
        'The design intent is continuous operation with one duty pump and one installed standby pump.',
        '2. Design Conditions',
        'Normal operating pressure at the discharge header shall be 10 bar(g). Maximum design pressure shall be 12 bar(g).',
        'Normal water temperature is 25 C. The equipment shall be suitable for an ambient temperature range of 5 C to 45 C.',
        'The suction source is atmospheric storage tank TK-101. Minimum liquid level shall maintain a positive suction head of 3.0 m.',
        '3. Process Description',
        'Pump P-101A shall operate as the duty machine. Pump P-101B shall be configured for automatic standby start on low discharge pressure.',
        'A common 4 in carbon-steel discharge line shall connect the pump manifold to header H-100.',
        'Each pump shall have a suction isolation valve, discharge isolation valve, non-return valve, pressure indicator, and drain connection.',
    ]),
    ('02 — Mechanical and Instrumentation Requirements', [
        '4. Pump Mechanical Requirements',
        'Pumps shall be horizontal end-suction centrifugal units with a minimum hydraulic efficiency of 72 percent at the rated point.',
        'Materials of construction: cast iron casing, stainless-steel shaft, and mechanical seal compatible with treated process water.',
        'The pump casing design pressure shall be not less than 16 bar(g). Flanged connections shall comply with ASME Class 150.',
        'The motor shall be TEFC, 415 V, three phase, 50 Hz, and suitable for variable-frequency-drive operation.',
        '5. Instrumentation and Controls',
        'Pressure transmitter PT-101 shall be installed on the common discharge header and shall provide a 4-20 mA signal to the PLC.',
        'A low-pressure alarm shall initiate automatic start of the standby pump after a configurable 10 second delay.',
        'Local pressure gauges shall have a range of 0 to 16 bar(g) and an accuracy class of 1.0 or better.',
        'NOTE: Install isolation valve V-12 upstream of PT-101 to permit transmitter maintenance without shutting down the header.',
        'All instrument tags shall be stainless-steel and permanently marked with the tag number and service description.',
    ]),
    ('03 — Installation, Testing, and Acceptance', [
        '6. Piping and Installation',
        'Piping shall be supported independently of pump nozzles. Field welds shall be visually inspected and pressure tested before commissioning.',
        'Provide eccentric reducers on horizontal pump suction piping with the flat side up to prevent gas pockets.',
        'Drain lines shall terminate at the closed-drain collection point CD-100. Temporary hoses are not permitted for permanent operation.',
        '7. Factory and Site Acceptance Tests',
        'The supplier shall perform a hydrostatic test at 1.5 times design pressure and provide certified test records.',
        'Site commissioning shall verify duty/standby changeover, low-pressure alarm, valve stroke direction, and pressure-indicator calibration.',
        'A performance test shall demonstrate 120 m3/h at the specified discharge pressure with stable operation for not less than 60 minutes.',
        '8. Documentation',
        'Submit certified pump curves, material certificates, instrument data sheets, operating manuals, and recommended spare-parts lists.',
        'The vendor shall provide an as-built P&ID and final cable schedule within ten working days of successful commissioning.',
    ]),
]

REVISED = [
    ('01 — Process Design Basis', [
        'PROJECT: North Process Water Upgrade    DOCUMENT: PWS-100-SPEC',
        'REVISION B — ISSUED FOR CONSTRUCTION',
        '1. Purpose',
        'This specification defines the process and mechanical requirements for the process-water pump package serving Area 100.',
        'The package shall transfer filtered utility water from TK-101 to the distribution header at a nominal rate of 150 m3/h.',
        'The design intent is continuous operation with one duty pump and one installed standby pump.',
        '2. Design Conditions',
        'Normal operating pressure at the discharge header shall be 12 bar(g). Maximum design pressure shall be 16 bar(g).',
        'Normal water temperature is 25 C. The equipment shall be suitable for an ambient temperature range of 5 C to 45 C.',
        'The suction source is atmospheric storage tank TK-101. Minimum liquid level shall maintain a positive suction head of 3.0 m.',
        '3. Process Description',
        'Pump P-101A shall operate as the duty machine. Pump P-101B shall be configured for automatic standby start on low discharge pressure.',
        'A common 6 in carbon-steel discharge line shall connect the pump manifold to header H-100.',
        'Each pump shall have a suction isolation valve, discharge isolation valve, non-return valve, pressure indicator, and drain connection.',
        'NOTE: Add vibration monitor VM-101 on each pump bearing housing and transmit an alarm to the PLC.',
    ]),
    ('02 — Mechanical and Instrumentation Requirements', [
        '4. Pump Mechanical Requirements',
        'Pumps shall be horizontal end-suction centrifugal units with a minimum hydraulic efficiency of 75 percent at the rated point.',
        'Materials of construction: cast iron casing, stainless-steel shaft, and mechanical seal compatible with treated process water.',
        'The pump casing design pressure shall be not less than 20 bar(g). Flanged connections shall comply with ASME Class 300.',
        'The motor shall be TEFC, 415 V, three phase, 50 Hz, and suitable for variable-frequency-drive operation.',
        '5. Instrumentation and Controls',
        'Pressure transmitter PT-101 shall be installed on the common discharge header and shall provide a 4-20 mA signal to the PLC.',
        'A low-pressure alarm shall initiate automatic start of the standby pump after a configurable 5 second delay.',
        'Local pressure gauges shall have a range of 0 to 20 bar(g) and an accuracy class of 1.0 or better.',
        'NOTE: Install isolation valve V-12 upstream of PT-101 to permit transmitter maintenance without shutting down the header.',
        'All instrument tags shall be stainless-steel and permanently marked with the tag number and service description.',
        'NOTE: PLC logic shall alarm when vibration exceeds the vendor recommended alert threshold for 15 seconds.',
    ]),
    ('03 — Installation, Testing, and Acceptance', [
        '6. Piping and Installation',
        'Piping shall be supported independently of pump nozzles. Field welds shall be visually inspected and pressure tested before commissioning.',
        'Provide eccentric reducers on horizontal pump suction piping with the flat side up to prevent gas pockets.',
        'Drain lines shall terminate at the closed-drain collection point CD-100. Temporary hoses are not permitted for permanent operation.',
        '7. Factory and Site Acceptance Tests',
        'The supplier shall perform a hydrostatic test at 1.5 times design pressure and provide certified test records.',
        'Site commissioning shall verify duty/standby changeover, low-pressure alarm, valve stroke direction, vibration-monitor wiring, and pressure-indicator calibration.',
        'A performance test shall demonstrate 150 m3/h at the specified discharge pressure with stable operation for not less than 60 minutes.',
        '8. Documentation',
        'Submit certified pump curves, material certificates, instrument data sheets, operating manuals, and recommended spare-parts lists.',
        'The vendor shall provide an as-built P&ID, final cable schedule, and instrument loop drawings within ten working days of successful commissioning.',
    ]),
]

def create(path: Path, pages):
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = fitz.open()
    for page_number, (title, lines) in enumerate(pages, 1):
        page = doc.new_page(width=612, height=792)
        page.insert_text((55, 52), title, fontsize=17, fontname='hebo')
        page.insert_text((55, 74), f'PWS-100-SPEC | Page {page_number} of {len(pages)}', fontsize=9, color=(.35,.35,.35))
        y = 108
        for line in lines:
            page.insert_textbox(fitz.Rect(55,y,558,y+36), line, fontsize=10.5, fontname='helv', lineheight=1.25)
            y += 39
        page.draw_line((55,755),(558,755),color=(.5,.5,.5))
        page.insert_text((55,772), 'Synthetic sample generated for Document Delta & Grounded Chat evaluation.', fontsize=7, color=(.4,.4,.4))
    doc.save(path)
    doc.close()

create(OUT/'rev-a-process-water-spec.pdf', BASE)
create(OUT/'rev-b-process-water-spec.pdf', REVISED)
print(f'Created {OUT / "rev-a-process-water-spec.pdf"}')
print(f'Created {OUT / "rev-b-process-water-spec.pdf"}')
