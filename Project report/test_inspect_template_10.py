import os
import win32com.client

template_path = os.path.abspath(r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\Mini Project PPT Template.pptx")
ppt = win32com.client.Dispatch("PowerPoint.Application")
try:
    deck = ppt.Presentations.Open(template_path)
    print("Template slides count:", deck.Slides.Count)
    for i in range(1, deck.Slides.Count + 1):
        s = deck.Slides(i)
        footer_num = ""
        title = ""
        for sh in s.Shapes:
            if sh.HasTextFrame:
                if sh.Top < 150 and sh.Left < 100:
                    title = sh.TextFrame.TextRange.Text.replace('\r', ' ').replace('\n', ' ').strip()
                elif sh.Top > 740 and 660 < sh.Left < 740:
                    footer_num = sh.TextFrame.TextRange.Text.strip()
        print(f"Slide {i:2d}: Title='{title[:35]}' FooterNum='{footer_num}' ShapesCount={s.Shapes.Count}")
    deck.Close()
finally:
    ppt.Quit()
