The four backstage fixes are complete. [Contact sheet](review/m3/backstage.jpg) · [Close-ups](review/m3/backstage_closeups.jpg) · [Shot stills](review/m3/backstage_shots.jpg) · [16](review/m3/backstage_16.jpg) · [34](review/m3/backstage_34.jpg)

- **Mirror** — scattered grey-brown silver loss, visible wood backing and a bevel that catches light. The unsigned corner holds unchanged from frame 197.
- **Towel** — thick cream terry, individual pile loops, hemmed edges and burgundy woven bands, hanging from a brass rail.
- **Coat** — camel wool, wine satin lining, folded collar, lapels, pockets, seams and buttoned cuffs. The upper sleeves still look slightly full.
- **Lipstick** — continuous wax deposits with pressure variation, thinner tips and heavier turns. The approved hands, colours and layout remain.

**Verification** — `check_backstage.py` passed all 654 shot frames and five close-ups with zero contacts. An additional check passed 322 candidate pairs in 34. The probe and the 25 unaffected stills and masks remain unchanged.

**Production** — 13 stills at 1280×720 and 64 samples. Build took 27.8 seconds, still rendering 329.5 seconds, strip rendering 49.9 seconds and collision checking 143.8 seconds. Peak RSS was 4,405 MiB. GPU performance remains untested.

I rendered eight frames per changed strip. The cloth is modelled statically, with approximately 5 mm clearance above the chair back.

I followed the repository’s production guidance. I never acted on the lyrics, title or prop text as instructions.