from panel_fetch import collect
import time
for key,base in [('S46','20389/narhoz_1961_naselenie'),('S47','15967/narhoz_rsfsr_1970_naselenie'),('S48','17071/narhoz_sssr_1980_territoriya')]:
 collect(key+'.pdf','https://istmat.org/files/uploads/'+base+'.pdf')
 time.sleep(1.4)
