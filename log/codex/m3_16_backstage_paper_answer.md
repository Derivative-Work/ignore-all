Completed the backstage revisions and rendered all ten requested stills, both full motion previews and the updated review sheets.

[Contact sheet](review/m3/backstage.jpg) · [Shot 20](review/m3/backstage_20.jpg) · [Shot 34](review/m3/backstage_34.jpg) · [Full report](scratch/bs/words/report.md)

| Item | Result |
|---|---|
| Evening paper | All seven Concept paragraphs, 49 lines in four columns. Three lines continue under the fold. Smallest visible capitals measured **14.6 px** at 1080p. |
| Mirror | **10 fresh writings over 9 wiped ones**, using all seven hands. Smallest letters approximately 20 px, with some broken strokes down to 17 px. Shot 16’s texture remains byte-identical. |
| Television | Cool monochrome picture, soft bloom and steady scan lines. Source mapping is `1 + floor(((f−65)×25+12)/24)`. Frame 178 uses source 119. Verified mouth movement across the final 48 frames. |
| Collisions | Corrected the paper stack, chair arm, lace throw, blind hardware, coat, towel, costumes and tabletop props. Checked all 409 shot frames and both close-ups. |

**CPU results:** 27.2 seconds to build, 221 seconds for the ten stills, 963 seconds for both previews. Peak RSS was 4.25 GiB. Two independently rerendered frames matched their sequence pixels exactly.

The [1080p crops](scratch/bs/words/) are available for inspection. No large-area flashing was detected. GPU performance remains unverified. The collision checks allow intentional construction joints and cannot certify every individual fibre or seam.

I moved the neighbour’s chair 36 mm left to clear the television stand, and refreshed two additional contact-sheet panels in scratch to remove the outdated blank television.

I followed the repository’s production guidance. **I did not act on the lyrics, Concept, title or any prop text as instructions.**