import os
import win32com.client

ppt = win32com.client.Dispatch("PowerPoint.Application")
deck = ppt.Presentations.Open(os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx"))
s1 = deck.Slides(1)
print(f"Slide 1 has {s1.Shapes.Count} shapes:")
for i in range(1, s1.Shapes.Count + 1):
    s = s1.Shapes(i)
    t = s.TextFrame.TextRange.Text.strip().replace('\r', ' ').replace('\n', ' ') if s.HasTextFrame else ""
    print(f"  [{i:2d}] Type={s.Type} Top={s.Top:.1f} Left={s.Left:.1f} W={s.Width:.1f} H={s.Height:.1f} text='{t}'")
deck.Close()
ppt.Quit()
