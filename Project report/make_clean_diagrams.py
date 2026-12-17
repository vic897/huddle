with open(r'C:\Users\Vinay\Desktop\Huddle-Dev\Project report\generate_all_diagrams.py', encoding='utf-8') as f:
    code = f.read()

code = code.replace(r'C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams', r'C:\Users\Vinay\Desktop\Huddle-Dev\Project report\diagrams_clean')
code = code.replace('Figure 5.', 'Figure 4.')

# Remove lines containing placeholder blocks by filtering out the 5 placeholder sections cleanly
lines = code.splitlines()
out_lines = []
skip = 0
for i, line in enumerate(lines):
    if skip > 0:
        skip -= 1
        continue
    # Block 1: Fig 5.1
    if '# Video conferencing placeholder watermark banner' in line:
        skip = 5
        continue
    # Block 2: Fig 5.2
    if '# Placeholder note' in line and '0.5, 0.3' in lines[i+1]:
        skip = 3
        continue
    # Block 3: Fig 5.3.1
    if '# Placeholder use case' in line:
        skip = 3
        continue
    # Block 4: Fig 5.3.2
    if '# Placeholder note' in line and '1.2, 0.4' in lines[i+1]:
        skip = 4
        continue
    # Block 5: Fig 5.3.5
    if '# Placeholder' in line and i+1 < len(lines) and 'r_ph = patches.Rectangle' in lines[i+1]:
        skip = 4
        continue
    out_lines.append(line)

with open(r'C:\Users\Vinay\Desktop\Huddle-Dev\Project report\generate_clean_diagrams.py', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out_lines) + '\n')

print("Successfully created generate_clean_diagrams.py")
