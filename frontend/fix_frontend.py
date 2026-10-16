import re
with open("src/App.tsx", "r", encoding="utf-8") as f:
    content = f.read()

# Find the toggle derived button
idx = content.find("showDerived?")
if idx >= 0:
    # Find the closing div before the button
    prev = content.rfind("<div", 0, idx)
    prev_close = content.rfind("</div>", 0, idx)
    insert_pos = content.rfind("</div>", 0, prev_close)
    
    sys_html = '              {ms && <div style={{borderTop:"1px solid rgba(255,255,255,0.06)",marginTop:4,paddingTop:4}}>\n'
    sys_html += '                <div style={{fontSize:10,color:"#888",marginBottom:2}}>\u26a1 \u4f53\u7cfb\u8d44\u6e90</div>\n'
    sys_html += '                <div style={{display:"flex",justifyContent:"space-between",fontSize:11,padding:"2px 0"}}>\n'
    sys_html += '                  <span style={{color:"#999"}}>{SYSTEM_NAMES[ms]||ms} Lv{sd?.realm||0}</span>\n'
    sys_html += '                  <span style={{color:"#ffd700",fontWeight:"bold"}}>{player["\u7075\u529b\u503c"]||player["\u8840\u6e34\u503c"]||player["\u517d\u5316\u503c"]||player["\u673a\u68b0\u5ea6"]||player["\u7075\u80fd\u503c"]||player["\u9b54\u529b\u503c"]||player["\u5f02\u80fd\u503c"]||player["\u795e\u6027"]||player["\u4fe1\u4ef0\u529b"]||0}</span>\n'
    sys_html += '                </div>\n'
    sys_html += '              </div>}\n'
    
    content = content[:insert_pos] + sys_html + content[insert_pos:]
    with open("src/App.tsx", "w", encoding="utf-8") as f:
        f.write(content)
    print("System resource display added to frontend")
else:
    print("Marker not found")
