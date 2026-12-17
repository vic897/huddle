import fitz

doc = fitz.open('C:/Users/Vinay/Desktop/Huddle-Dev/Project report/HUDDLE_Mini_Project_Report_Revised.pdf')

print(f'Total pages in revised report: {len(doc)}')

# Audit Page 2 blank status
p2 = doc[1]
p2_text = p2.get_text().strip()
print(f'Page 2 (Certificate): "{p2_text}" (Is strictly blank: {len(p2_text) == 0})')

# Audit word spacing across all pages
abnormalities = []
for page_idx in range(len(doc)):
    page = doc[page_idx]
    words = page.get_text('words')
    for i in range(len(words) - 1):
        w1 = words[i]
        w2 = words[i+1]
        # same line
        if w1[5] == w2[5] and w1[6] == w2[6] and abs(w1[1] - w2[1]) < 3:
            gap = w2[0] - w1[2]
            # Normal word gap is 3 to 15 pt. Gaps > 25 pt on same line indicate stretched words
            if 25 < gap < 150:
                # filter out header/footer tabs and table headers
                if 'Dept' in w1[4] or 'CEC' in w1[4] or 'CONTENTS' in w1[4] or 'FIGURES' in w1[4] or 'Req' in w1[4]:
                    continue
                abnormalities.append((page_idx + 1, w1[4], w2[4], gap, w1[1]))

print(f'Total abnormal word gaps found (> 25 pt): {len(abnormalities)}')
for p, w1, w2, gap, y in abnormalities:
    print(f'  Page {p}: gap={gap:.1f}pt between "{w1}" and "{w2}" at y={y:.1f}')

# Check for single-character words separated like H U D D L E
letter_spacing_issues = []
for page_idx in range(len(doc)):
    page = doc[page_idx]
    words = page.get_text('words')
    for i in range(len(words) - 4):
        # 5 consecutive single-character words on the same line
        chars = [words[i+k] for k in range(5)]
        if all(len(c[4]) == 1 and c[5] == chars[0][5] and c[6] == chars[0][6] for c in chars):
            word_str = ''.join(c[4] for c in chars)
            letter_spacing_issues.append((page_idx + 1, word_str))

print(f'Total stretched letter sequences found: {len(letter_spacing_issues)}')
for p, seq in letter_spacing_issues:
    print(f'  Page {p}: stretched letters sequence "{seq}"')

# Verify placeholders for Video Conferencing
print('\n=== VERIFYING VIDEO CONFERENCING PLACEHOLDERS ===')
vc_pages = []
for page_idx in range(len(doc)):
    page = doc[page_idx]
    text = page.get_text()
    if 'VIDEO CONFERENCING' in text or 'Video Conferencing' in text:
        vc_pages.append(page_idx + 1)

print(f'Video Conferencing mentions/placeholders found on pages: {vc_pages}')
