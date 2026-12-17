import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

shots_dir = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\screenshots"
fig, ax = plt.subplots(figsize=(10, 5), dpi=300)
ax.set_facecolor("#FAFAFA")
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis('off')

# Outer dashed border
rect = patches.FancyBboxPatch((0.5, 0.5), 9.0, 4.0, boxstyle="round,pad=0.2", 
                              ec="#D97706", fc="#FFFBEB", lw=2, ls="--")
ax.add_patch(rect)

# Icon / Callout
ax.text(5.0, 3.4, "[ PLACEHOLDER — MODULE UNDER DEVELOPMENT ]", 
        fontsize=12, fontweight='bold', ha='center', va='center', color="#B45309", fontfamily='serif')

ax.text(5.0, 2.5, "VIDEO CONFERENCING & LIVE PEER HUDDLES", 
        fontsize=15, fontweight='bold', ha='center', va='center', color="#92400E", fontfamily='serif')

desc = (
    "The Video Conferencing module is currently under active development and is intentionally\n"
    "reserved for future integration. In accordance with project reporting guidelines, live video\n"
    "streaming, WebRTC mesh topologies, and in-call screen sharing are excluded from the current\n"
    "File Sharing release milestone. Genuine application screenshots will be inserted here upon completion."
)
ax.text(5.0, 1.4, desc, fontsize=8.5, ha='center', va='center', color="#78350F", fontfamily='serif', style='italic')

plt.tight_layout()
plt.savefig(os.path.join(shots_dir, "Fig_7_13_Video_Conferencing_Placeholder.png"), dpi=300)
plt.close()
print("Saved Fig_7_13_Video_Conferencing_Placeholder.png!")
