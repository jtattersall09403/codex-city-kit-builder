"""Verify all primary receipts and add a second recorded angle for a screen obstruction."""
import diagnostics
from sweep import sheet,row,by_shell
shot='HomeThorn_Vicecanons'
sheet([(shot,k) for k in ('Entry','Work','Loft')],'screens','Vicecanons    /    Screen and opposing sightlines',3,width=368)
