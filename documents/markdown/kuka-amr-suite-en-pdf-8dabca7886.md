<!-- export-segment: 1 -->

g 
Software

KUKA.AMR 
Suite 
2.4 


Operating 
and 
Programming 
Instructions 


Issued: 
25.07.2025 
KUKA.AMR 
Suite 
2.4 
V2 
KUKA 
Robotics 
Guangdong

<!-- export-segment: 2 -->

KUKA.AMR 
Suite 
2.4 


© 
Copyright 
2025 
KUKA 
Robotics 
Guangdong 
Co., 
Ltd. 
No.3, 
Liaoxin 
Road 
Beijiao 
Town, 
Shunde 
District, 
Foshan 
City 
Guangdong 
Province 
China 


This 
documentation 
or 
excerpts 
therefrom 
may 
not 
be 
reproduced 
or 
disclosed 
to 
third 
parties 


without 
the 
express 
permission 
of 
KUKA 
Robotics 
Guangdong 
Co., 
Ltd. 
Other 
functions 
not 
described 
in 
this 
documentation 
may 
be 
operable 
in 
the 
controller. 
The 
user 
has 
no 
claims 
to 
these 
functions, 
however, 
in 
the 
case 
of 
a 
replacement 
or 
service 
work. 


We 
have 
checked 
the 
content 
of 
this 
documentation 
for 
conformity 
with 
the 
hardware 
and 
software 
described. 
Nevertheless, 
discrepancies 
cannot 
be 
precluded, 
for 
which 
reason 
we 
are 
not 
able 
to 
guarantee 
total 
conformity. 
The 
information 
in 
this 
documentation 
is 
checked 
on 
a 
regular 
basis, 
however, 
and 
necessary 
corrections 
will 
be 
incorporated 
in 
the 
subsequent 
edition. 


Subject 
to 
technical 
alterations 
without 
an 
effect 
on 
the 
function. 
KIM-PS5-DOC 
Original 
documentation 


Publication: 
Pub 
KUKA.AMR 
Suite 
2.4 
(PDF) 
en 
PB26988 
Book 
structure: 
KUKA.AMR 
Suite 
2.4 
V1.26 
BS23479 
Version: 
KUKA.AMR 
Suite 
2.4 
V2 


2/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 3 -->

KUKA.AMR 
Suite 
2.4 


Contents 


1 
Introduction.............................................................................................. 
7 


1.1 
Target 
group.......................................................................................................... 
7 


1.2 
Representation 
of 
warnings 
and 
notes................................................................. 
7 
1.3 
Trademarks............................................................................................................ 
7 


1.4 
License 
terms........................................................................................................ 
8 


1.5 
Terms 
used............................................................................................................ 
8 


2 
Product 
description................................................................................. 
9 


2.1 
Product 
description................................................................................................ 
9 


2.2 
Intended 
use 
and 
misuse...................................................................................... 
9 


3 
Installation................................................................................................ 
11 


3.1 
System 
requirements............................................................................................. 
11 


3.2 
Installing 
KUKA.AMR 
Suite................................................................................... 
11 


3.3 
Running 
KUKA.AMR 
Suite.................................................................................... 
11 


4 
Graphical 
user 
interface......................................................................... 
13 


4.1 
Overview................................................................................................................ 
13 


4.2 
Switching 
between 
regular 
and 
advanced 
user 
interfaces.................................. 
14 


4.3 
KMP 
list................................................................................................................. 
15 


4.4 
Switching 
between 
languages............................................................................... 
17 


4.5 
Software 
version.................................................................................................... 
18 


4.6 
Stop 
button............................................................................................................ 
19 
4.7 
Wizard.................................................................................................................... 
19 


4.7.1 
Quick 
Start............................................................................................................. 
19 


4.7.2 
Quick 
demonstration 
............................................................................................ 
22 


5 
Configuration............................................................................................ 
29 


5.1 
Establishing 
a 
wired 
connection........................................................................... 
29 


5.2 
Wireless 
network 
configuration............................................................................. 
30 
5.2.1 
WIFI....................................................................................................................... 
31 
5.2.2 
5G.......................................................................................................................... 
33 


5.3 
Hardware 
check..................................................................................................... 
34 


5.4 
Fleet 
manager 
configuration................................................................................. 
36 


5.4.1 
KUKA.AMR 
Fleet 
configuration............................................................................. 
36 
5.4.2 
VDA5050 
configuration.......................................................................................... 
37 


5.4.3 
CarryManager 
(CM) 
configuration......................................................................... 
39 


5.5 
Time 
synchronization............................................................................................. 
39 


5.5.1 
Synchronization 
with 
the 
local 
time...................................................................... 
40 


5.5.2 
Synchronization 
with 
a 
local 
NTP 
server............................................................. 
40 


5.5.3 
Synchronization 
with 
a 
public 
NTP 
server........................................................... 
40 


5.6 
Power 
management.............................................................................................. 
41 


5.6.1 
Battery 
power 
cut-off............................................................................................. 
41 


5.6.2 
Sleep 
mode........................................................................................................... 
41 


5.7 
Speaker 
language 
and 
volume............................................................................. 
42 


5.8 
Obstacle 
avoidance............................................................................................... 
43 
5.9 
Behavior................................................................................................................. 
52 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
3/190

<!-- export-segment: 4 -->

KUKA.AMR 
Suite 
2.4 


5.10 
Speed 
and 
tolerance............................................................................................. 
53 


5.11 
QR 
code 
type........................................................................................................ 
54 


5.12 
Checking 
the 
vehicle 
receiver 
FNC...................................................................... 
56 


5.13 
Trailer 
model 
configuration.................................................................................... 
57 


5.14 
Robot 
size 
configuration........................................................................................ 
58 


5.15 
KMP+ 
parameter 
configuration............................................................................. 
59 


6 
Basic 
controller 
commands................................................................... 
61 


6.1 
Jogging.................................................................................................................. 
61 


6.2 
Commonly 
used 
commands.................................................................................. 
62 


6.3 
Turn 
command....................................................................................................... 
64 


6.4 
Controller 
module 
parameters............................................................................... 
66 


7 
Navigation 
commissioning..................................................................... 
69 


7.1 
Creating 
and 
managing 
maps............................................................................... 
69 


7.1.1 
Viewing 
current 
maps............................................................................................ 
69 


7.1.2 
Creating 
a 
SLAM 
map.......................................................................................... 
70 


7.1.2.1 
SLAM 
mapping 
best 
practices.............................................................................. 
74 


7.1.3 
Renaming 
a 
map 
in 
the 
KMP............................................................................... 
75 


7.1.4 
Deleting 
a 
map 
from 
the 
KMP.............................................................................. 
76 


7.1.5 
Downloading 
maps 
to 
the 
PC............................................................................... 
77 


7.1.6 
Opening 
a 
Map 
in 
KUKA.AMR 
Suite.................................................................... 
78 


7.1.7 
Cleaning 
and 
editing 
a 
map.................................................................................. 
79 


7.1.8 
Uploading 
a 
map 
to 
the 
KMP............................................................................... 
82 


7.1.9 
Activating 
a 
map 
on 
the 
KMP............................................................................... 
83 


7.1.10 
Deploying 
a 
map 
to 
multiple 
KMPs...................................................................... 
83 


7.1.11 
Uploading 
a 
map 
to 
KUKA.AMR 
Fleet................................................................. 
83 


7.1.12 
Extending 
a 
SLAM 
map........................................................................................ 
84 


7.1.12.1 
Using 
raw 
map 
data 
vs. 
PGM 
image 
file............................................................. 
86 


7.1.12.2 
Extended 
map 
offset............................................................................................. 
86 


7.1.13 
Batch 
map 
uploading 
and 
activation.................................................................... 
87 


7.2 
Localizing 
the 
KMP 
on 
a 
SLAM 
map................................................................... 
88 


7.3 
Feature 
extension.................................................................................................. 
91 


7.4 
Creating 
or 
updating 
ground 
texture 
maps.......................................................... 
93 


7.4.1 
Creating 
or 
updating 
ground 
texture 
features 
in 
SLAM 
Texture 
Mapping 
Mode...................................................................................................................... 
94 


7.4.2 
Creating 
or 
updating 
ground 
texture 
maps 
in 
Color 
Strip 
Texture 
Mapping 
Mode...................................................................................................................... 
99 


7.5 
Fine 
localization 
models........................................................................................ 
103 


7.5.1 
Rack/holder/tray 
model.......................................................................................... 
103 
7.5.1.1 
Examples............................................................................................................... 
115 


7.5.1.2 
Use 
cases.............................................................................................................. 
117 


7.5.2 
Reflective 
sticker 
models...................................................................................... 
119 


7.6 
Navigation 
mode.................................................................................................... 
126 


7.7 
Safety 
strategy....................................................................................................... 
126 


7.8 
Navigation 
map...................................................................................................... 
128 


8 
Deploying 
and 
upgrading 
KUKA.AMR 
OS............................................ 
131 


8.1 
Upgrading 
a 
single 
KMP....................................................................................... 
131 


8.2 
Upgrading 
multiple 
KMPs...................................................................................... 
132 


4/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 5 -->

KUKA.AMR 
Suite 
2.4 


8.3 
Deploying 
the 
AI 
dependency 
package................................................................ 
135 


8.4 
Upgrading 
the 
KMP 
screen 
firmware................................................................... 
136 


9 
Business 
and 
navigation 
maps 
management...................................... 
139 


9.1 
Editing 
a 
navigation 
map...................................................................................... 
139 


9.2 
Creating/editing 
a 
business 
map.......................................................................... 
140 


9.2.1 
Editing 
operation.................................................................................................... 
141 


9.3 
Binding 
a 
business 
map 
to 
a 
navigation 
map...................................................... 
145 


9.4 
Querying 
linked 
maps 
in 
the 
KMP........................................................................ 
147 


9.5 
Loading 
linked 
maps 
to 
the 
KMP......................................................................... 
148 


9.6 
Downloading 
linked 
maps 
to 
the 
PC.................................................................... 
150 


9.7 
Setting 
the 
KMP 
on 
linked 
maps.......................................................................... 
151 


9.8 
Deleting 
linked 
maps 
in 
the 
KMP......................................................................... 
153 


10 
Robot 
control 
system.............................................................................. 
155 


10.1 
Limitations/Preconditions....................................................................................... 
155 


10.2 
Activating/Deactivating 
scheduling 
from 
KUKA.AMR 
Suite.................................. 
155 


10.3 
Entering 
a 
container.............................................................................................. 
157 


10.4 
Scheduling 
a 
single 
mission................................................................................. 
158 


10.5 
Executing 
command 
scripts.................................................................................. 
160 


11 
Troubleshooting....................................................................................... 
167 


11.1 
Online 
diagnosis.................................................................................................... 
167 


11.1.1 
Controller 
status.................................................................................................... 
167 


11.1.2 
KUKA.AMR 
OS 
control 
module 
message 
codes................................................. 
169 


11.1.3 
Viewing 
the 
LiDAR 
scan 
data............................................................................... 
171 


11.1.4 
Viewing 
LiDAR 
point 
cloud 
and 
location 
status................................................... 
172 


11.1.5 
Viewing 
the 
obstacle 
map..................................................................................... 
173 


11.1.6 
Viewing 
QR 
code 
detection 
results...................................................................... 
174 


11.1.7 
Viewing 
the 
safety 
PLC 
status.............................................................................. 
177 


11.2 
Obtaining 
logs........................................................................................................ 
182 


11.2.1 
Obtaining 
KUKA.AMR 
OS 
logs............................................................................. 
182 


11.2.2 
Obtaining 
reflective 
sticker 
detection 
logs............................................................ 
184 


11.2.3 
Obtaining 
fine 
localization 
logs............................................................................. 
185 


12 
KUKA 
Service........................................................................................... 
187 


12.1 
Requesting 
support............................................................................................... 
187 


12.2 
KUKA 
Customer 
Support...................................................................................... 
187 


Index 
189 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
5/190

<!-- export-segment: 6 -->

KUKA.AMR 
Suite 
2.4 


6/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 7 -->

KUKA.AMR 
Suite 
2.4 


1 
Introduction 


1.1 
Target 
group 
This 
documentation 
is 
aimed 
at 
KUKA 
AMR 
integrators 
and/or 
operators 
with 
the 
following 
knowledge 
and 
skills: 


• 
Basic 
knowledge 
of 
the 
KMP 
(KUKA 
Mobile 
Platform) 
• 
Basic 
knowledge 
of 
KUKA.AMR 
OS 
• 
Basic 
knowledge 
of 
KUKA.AMR 
Fleet 
1.2 
Representation 
of 
warnings 
and 
notes 
Safety 


These 
warnings 
are 
provided 
for 
safety 
purposes 
and 
must 
be 
observed. 



DANGER
These 
warnings 
mean 
that 
it 
is 
certain 
or 
highly 
probable 
that 
death 
or 
severe 
injuries 
will 
occur 
if 
no 
precautions 
are 
taken. 



WARNING 


These 
warnings 
mean 
that 
death 
or 
severe 
injuries 
may 
occur 
if 
no 
precautions 
are 
taken. 



CAUTION 


These 
warnings 
mean 
that 
minor 
injuries 
may 
occur 
if 
no 
precautions 
are 
taken. 


NOTICE
These 
warnings 
mean 
that 
damage 
to 
property 
may 
occur, 
if 
no 
precautions 
are 
taken. 


These 
warnings 
contain 
references 
to 
safety-relevant 
information 
or 
general 
safety 
measures. 
These 
warnings 
do 
not 
refer 
to 
individual 
hazards 
or 
individual 
precautionary 
measures. 


This 
warning 
draws 
attention 
to 
procedures 
which 
serve 
to 
prevent 
or 
remedy 
emergencies 
or 
malfunctions: 



SAFETYINSTRUCTION
The 
following 
procedure 
must 
be 
followed 
exactly! 
Procedures 
marked 
with 
this 
warning 
must 
be 
followed 
exactly. 
Notices 


These 
notices 
serve 
to 
make 
your 
work 
easier 
or 
contain 
references 
to 
further 
information. 



Tip 
to 
make 
your 
work 
easier 
or 
reference 
to 
further 
information 


Trademarks 
Windows 
is 
a 
trademark 
of 
Microsoft 
Corporation. 


Introduction 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
7/190

<!-- export-segment: 8 -->

KUKA.AMR 
Suite 
2.4 


Introduction

GIMP 
is 
a 
registered 
trademark 
of 
the 
Free 
Software 
Foundation. 


1.4 
License 
terms 


The 
KUKA 
license 
terms 
and 
the 
license 
terms 
of 
the 
open-source 
software 
used 
can 
be 
found 
under 
the 
LICENSE 
folder 
in 
the 
KUKA.AMR 
Suite 
installation 
directory. 


1.5 


Terms 
used 


Term 
Description 
AMR 
Autonomous 
Mobile 
Robot 
Core 
panel 
The 
main 
control 
unit 
of 
an 
AMR 
IMU 
Inertial 
Measurement 
Unit 
IPC 
Industrial 
Personal 
Computer 
Computer 
type 
for 
use 
in 
industrial 
plants 
KMP 
KUKA 
Mobile 
Platform 
Odometer 
Sensor 
that 
measures 
the 
distance 
traveled 
Pose 
A 
position 
on 
a 
map 
that 
is 
defined 
by 
an 
orientation 
angle 
in 
addition 
to 
its 
X 
and 
Y 
values. 
LiDAR 
Light 
Detection 
And 
Ranging 
Method 
for 
optical 
distance 
and 
speed 
measurement 
Landmark 
Orientation 
point 
for 
the 
mobile 
platform, 
which 
can 
consist 
of 
QR 
codes, 
reflective 
columns 
or 
reflective 
stickers 
SLAM 
Simultaneous 
Localization 
and 
Mapping 
Method 
in 
which 
the 
mobile 
platform 
creates 
a 
map 
of 
its 
environment 
and 
simultaneously 
determines 
its 
position 
within 
that 
map 


8/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 9 -->

KUKA.AMR 
Suite 
2.4 


2 
Product 
description 


2.1 
Product 
description 
KUKA.AMR 
Suite 
provides 
the 
required 
functions 
to 
commission, 
configure, 
and 
maintain 
the 
KMPs. 


Features 


Features 
provided 
by 
KUKA.AMR 
Suite 
include: 


• 
Open 
box 
check: 
KUKA.AMR 
Suite 
provides 
interfaces 
for 
KMP 
hardware 
condition 
check 
to 
ensure 
the 
hardware’s 
integrity. 
• 
KMP 
commissioning: 
KUKA.AMR 
Suite 
provides 
interfaces 
for 
KMP 
commissioning, 
including 
WIFI 
and 
5G 
network 
setup. 
• 
Configuration: 
KUKA.AMR 
Suite 
provides 
interfaces 
for 
KMP 
configuration, 
including: 
‒Setting 
speed 
limits 
‒Sleep 
strategy 
‒Speaker 
volume 
limitation 
‒Sensor 
calibration 
‒LiDAR 
configuration 
‒Upper/lower 
cameras 
‒3D 
cameras 
‒Jogging 


• 
Mapping 
and 
map 
extension 
(LiDAR 
SLAM, 
Reflectors 
and 
QR 
code) 
• 
Localization 
of 
KMPs 
in 
a 
SLAM 
map 
• 
Fine 
localization 
model 
management 
‒Model 
creation 
(Racks, 
brackets, 
reflectors) 
‒Model 
testing/validation 


• 
Deployment 
and 
upgrade 
of 
KUKA.AMR 
OS 
• 
Troubleshooting 
and 
diagnosis 
Compatibility 


KUKA.AMR 
Suite 
2.x 
is 
compatible 
with 
the 
following: 


• 
KUKA.AMR 
OS 
2.0 
or 
later 
• 
KUKA.AMR 
Fleet 
1.20 
or 
later 
NOTICE
For 
KUKA.AMR 
OS 
2.0 
or 
later, 
it 
is 
recommended 
to 
use 
the 
latest 


version 
of 
KUKA.AMR 
Suite. 


Intended 
use 
and 
misuse 


Intended 
use 


KUKA.AMR 
Suite 
is 
intended 
exclusively 
for 
the 
commissioning, 
configuration 
and 
control 
of 
KUKA 
KMPs. 


Product 
description 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
9/190

<!-- export-segment: 10 -->

KUKA.AMR 
Suite 
2.4 


Misuse 


Any 
use 
or 
application 
deviating 
from 
the 
intended 
use 
is 
deemed 
to 
be 
misuse 
and 
is 
not 
allowed. 
KUKA 
Deutschland 
GmbH 
is 
not 
liable 
for 
any 
damage 
resulting 
from 
such 
misuse. 
The 
risk 
lies 
entirely 
with 
the 
user. 


Product 
description 


10/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 11 -->

KUKA.AMR 
Suite 
2.4 


3 
Installation 


3.1 
System 
requirements 
Hardware 


• 
Memory: 
8 
GB 
or 
more 
• 
Storage: 
4 
GB 
or 
more 
• 
Wired 
Ethernet 
connection 
• 
Wireless 
Ethernet 
connection 
Software 


• 
Operating 
system: 
Windows 
10 
or 
later 
3.2 
Installing 
KUKA.AMR 
Suite 
KUKA.AMR 
Suite 
is 
a 
portable 
software 
package. 
It 
is 
delivered 
as 
a 
zip 
file. 
No 
installation 
wizard 
or 
script 
is 
required. 
Simply 
unzip 
the 
file 
into 
the 
desired 
folder. 
This 
allows 
for 
installing 
multiple 
versions 
of 
KUKA.AMR 
Suite 
on 
the 
same 
PC. 


3.3 
Running 
KUKA.AMR 
Suite 
To 
run 
KUKA.AMR 
Suite, 
browse 
to 
the 
installation 
folder 
and 
double-click 
the 
executable 
file 
KUKA.AMR 
Suite 
2.x.exe. 


User 
Data 
Location 


User-generated 
data, 
such 
as 
object 
models, 
downloaded 
maps 
from 
the 
KMP, 
are 
saved 
in 
the 
user-selected 
folder. 


Updating 


Since 
KUKA.AMR 
Suite 
is 
a 
portable 
software 
package, 
there 
is 
no 
updating 
process. 
Simply 
install 
the 
new 
version 
as 
described 
in 
(>>> 
3.2 
"Installing 
KUKA.AMR 
Suite" 
Page 
11). 


Uninstallation 


To 
uninstall 
KUKA.AMR 
Suite, 
simply 
delete 
the 
installation 
folder. 


Installation 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
11/190

<!-- export-segment: 12 -->

Installation 


KUKA.AMR 
Suite 
2.4 


12/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 13 -->

KUKA.AMR 
Suite 
2.4 


4 
Graphical 
user 
interface 


4.1 
Overview 
Fig.4-1:Overview


Item 
Description 


1 
Main 
Menu 


KUKA.AMR 
Suite 
software 
includes 
six 
major 
modules: 


• 
Wizard: 
A 
quick 
start 
wizard 
to 
set 
up 
the 
KMP. 
• 
BaseInfo: 
Basic 
information 
of 
the 
KMP. 
• 
Controller: 
The 
status 
of 
the 
KUKA.AMR 
OS 
control 
module. 
Also, 
some 
basic 
commands 
can 
be 
found 
here. 
Refer 
to 
(>>> 
6.2 
"Commonly 
used 
commands" 
Page 
62) 
and 
(>>> 
11.1.1 
"Controller 
status" 
Page 
167) 
for 
more 
information. 
• 
Navigation: 
Environment 
mapping, 
Fine 
Localization 
Model 
Creation, 
Location 
initialization. 
• 
App: 
Simple 
KMP 
control. 
• 
Log: 
Logging. 
2 
KMP 
List 


3 
Navigation 
Bar 


4 
Jogging 
Panel 


Refer 
to 
(>>> 
6.1 
"Jogging" 
Page 
61) 
for 
more 
information. 


5 


Page 
Area 


6 
Status 
Bar 


7 
Language 
Selection 
and 
Software 
Version 
information 


Graphical 
user 
interface 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
13/190

<!-- export-segment: 14 -->

KUKA.AMR 
Suite 
2.4 


Graphical 
user 
interface

4.2 
Switching 
between 
regular 
and 
advanced 
user 
interfaces 


Regular 
user 
interface 


The 
regular 
user 
interface 
allows 
the 
user 
to 
perform 
non-critical 
tasks. 
These 
include 
changing 
the 
WIFI 
settings, 
configuring 
communication 
with 
a 
fleet 
manager, 
KMP 
time 
synchronization, 
creating 
and 
managing 
maps 
and 
models, 
viewing 
the 
KMP 
status 
etc. 



Fig. 
4-2: 
Regular 
user 
interface 
Advanced 
user 
interface 


The 
advanced 
user 
interface 
allows 
trained 
and 
experienced 
users 
to 
perform 
calibration 
and 
configuration 
related 
to 
the 
hardware. 



Fig. 
4-3: 
Advanced 
user 
interface 


Switching 
from 
regular 
to 
advanced 
user 
interface 


1. 
Click 
Sign 
in 
in 
the 
upper-right 
corner 
of 
the 
main 
page. 
2. 
Enter 
the 
User 
Name 
and 
Password 
in 
the 
pop-up 
window. 
The 
User 
Name 
is 
kuka. 
The 
password 
can 
be 
obtained 
from 
KUKA. 
3. 
Click 
OK 
and 
wait 
for 
KUKA.AMR 
Suite 
to 
restart 
automatically. 
14/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 15 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
4-4: 
Sign 
in 
Switching 
from 
advanced 
to 
regular 
user 
interface 


1. 
Click 
Sign 
out 
in 
the 
upper-right 
corner 
of 
the 
main 
page. 
2. 
Click 
OK 
and 
wait 
for 
KUKA.AMR 
Suite 
to 
restart 
automatically. 
Fig. 
4-5: 
Sign 
out 



• 
After 
installation, 
the 
regular 
user 
interface 
is 
activated. 
• 
For 
subsequent 
restarts, 
the 
selected 
interface 
is 
preserved. 
4.3 
KMP 
list 
KMP 
connection 
Fig. 
4-6: 
KMP 
list 
management 


Item 
Description 
AddIP 
Add 
a 
KMP 
to 
the 
KMP 
list. 
The 
KMP’s 
IP 
address 
must 
be 
entered 
in 
the 
IPAddr 
text 
field 
first. 
Delete 
Remove 
the 
selected 
KMP 
from 
the 
KMP 
list. 
Modify 
Modify 
the 
IP 
address 
of 
the 
selected 
KMP 
from 
the 
KMP 
list. 
Note 
that 
this 
change 
only 
affects 
the 
KMP 
list 
on 
KUKA.AMR 
Suite, 
not 
the 
actual 
IP 
address 
of 
the 
KMP. 
Refresh 
Update 
the 
connection 
states 
of 
the 
KMPs 
in 
the 
KMP 
list. 


Graphical 
user 
interface 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
15/190

<!-- export-segment: 16 -->

Graphical 
user 
interface 


KUKA.AMR 
Suite 
2.4 


KMP 
states 



Fig. 
4-7: 
Different 
KMP 
states 


State 
Description 
Notes 
Disconnected 
The 
KMP 
is 
disconnected. 
Connected 
KUKA.AMR 
Suite 
can 
detect 
the 
heartbeat 
from 
the 
KMP 
but 
cannot 
determine 
its 
state. 
KUKA.AMR 
OS 
is 
in 
an 
error 
state. 
AutoMode 
The 
KMP 
is 
under 
the 
control 
of 
KUKA.AMR 
Fleet 
or 
another 
fleet 
management 
system. 
DebugMode 
The 
KMP 
is 
under 
the 
control 
of 
KUKA.AMR 
Suite. 
Refer 
to 
(>>> 
6 
"Basic 
controller 
commands" 
Page 
61) 
for 
details. 
ManualMode 
The 
KMP 
is 
under 
the 
control 
of 
the 
remote 
controller. 
BrakeRelease-
Mode 
The 
drive 
motor 
brakes 
are 
released. 
The 
KMP 
can 
be 
pushed. 


16/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 17 -->

KUKA.AMR 
Suite 
2.4 


Switching 
between 
operating 
modes 


Operating 
mode 
Procedure 
Notes 
AutoMode 
Set 
the 
hardware 
switch 
button 
on 
the 
KMP 
to 
AutoMode, 
and 
ensure 
that 
the 
KMP 
has 
not 
been 
forced 
into 
DebugMode 
using 
KUKA.AMR 
Suite. 
1. 
Refer 
to 
the 
hardware 
documentation 
for 
information 
about 
the 
hardware 
switch. 
2. 
While 
the 
hardware 
switch 
button 
on 
the 
KMP 
is 
in 
AutoMode, 
Debug1. 
Some 
KMP 
models 
can 
be 
set 
to 
Mode 
DebugMode 
using 
the 
hardware 
switch 
button. 
In 
this 
case, 
just 
set 
the 
hardware 
switch 
button 
on 
the 
KMP 
to 
DebugMode. 
2. 
Some 
KMP 
models 
don’t 
have 
a 
DebugMode 
option 
on 
their 
switch 
buttons. 
In 
this 
case, 
set 
the 
hardware 
switch 
button 
to 
AutoMode, 
and 
then 
use 
KUKA.AMR 
Suite 
to 
send 
“Force 
DebugMode” 
command 
to 
the 
KMP 
to 
force 
it 
into 
DebugMode. 
KUKA.AMR 
Suite 
can 
send 
“Force 
DebugMode” 
command 
to 
the 
KMP 
to 
force 
it 
into 
DebugMode. 
Refer 
to 
(>>> 
6 
"Basic 
controller 
commands" 
Page 
61) 
for 
details. 
3. 
While 
the 
hardware 
switch 
button 
on 
the 
KMP 
is 
in 
AutoMode, 
and 
the 
KMP 
has 
been 
forced 
into 
DebugMode, 
it 
can 
be 
restored 
to 
AutoMode 
by 
pressing 
“Restore 
Auto-
Mode”. 
Manual-
Mode 
Set 
the 
hardware 
switch 
button 
on 
the 
KMP 
to 
ManualMode. 
BrakeReleaseMode 
Refer 
to 
the 
hardware 
documentation 
to 
learn 
how 
to 
set 
the 
KMP 
into 
BrakeReleaseMode. 


Switching 
between 
languages 


Procedure 


1. 
Click 
the 
three 
horizontal 
lines 
icon 
on 
the 
top-right 
corner 
and 
select 
Language. 
Fig. 
4-8: 
Language 
and 
version 
menu 
item 


2. 
Select 
Chinese 
or 
English 
in 
the 
drop-down 
box 
and 
click 
OK. 
Graphical 
user 
interface 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
17/190

<!-- export-segment: 18 -->

KUKA.AMR 
Suite 
2.4 


Graphical 
user 
interface 



Fig. 
4-9: 
Pop-up 
window 
of 
language 
switching 



KUKA.AMR 
Suite 
will 
automatically 
restart 
after 
the 
language 
switch. 


4.5 
Software 
version 
To 
view 
the 
version 
of 
the 
KUKA.AMR 
Suite, 
click 
the 
three 
horizontal 
lines 
icon 
on 
the 
top-right 
corner 
and 
select 
SoftwareVersion. 



Fig. 
4-10: 
Language 
and 
version 
menu 
item 



Fig. 
4-11: 
Software 
version 
information 


Item 
Description 
Version 
Main 
software 
version 
of 
KUKA.AMR 
Suite. 
Build 
data 
Compilation 
date 
and 
time 
of 
the 
current 
version. 


18/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 19 -->

KUKA.AMR 
Suite 
2.4 


Item 
Description 
Commit 
id 
git 
commit 
ID 
of 
the 
current 
version 
compilation. 
Plugin 
version 
Plugin 
version. 
Path 
Path 
of 
the 
KUKA.AMR 
Suite 
executable 
file. 


Stop 
button 


The 
Stop 
button 
allows 
the 
user 
to 
stop 
the 
KMP’s 
motion. 



Fig. 
4-12: 
Stop 
button 


4.7 
Wizard 
4.7.1 
Quick 
Start 
The 
Quick 
Start 
configuration 
wizard 
guides 
the 
user 
through 
the 
configuration 
procedures. 


1. 
Select 
Quick 
Start 
in 
the 
drop-down 
menu 
list. 
Establish 
a 
wired 
connection 
to 
the 
KMP. 
Follow 
the 
guidance 
on 
the 
page 
to 
establish 
a 
wired 
connection 
to 
the 
KMP. 
Refer 
to 
(>>> 
5.1 
"Establishing 
a 
wired 
connection" 
Page 
29) 
for 
more 
information. 



Graphical 
user 
interface 


Fig. 
4-13: 
Wired 
connection 
to 
the 
KMP 


2. 
Configure 
the 
wireless 
network. 
Refer 
to 
(>>> 
5.2 
"Wireless 
network 
configuration" 
Page 
30) 
for 
more 
information. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
19/190

<!-- export-segment: 20 -->

KUKA.AMR 
Suite 
2.4 


Graphical 
user 
interface 



Fig. 
4-14: 
Wireless 
network 
configuration 


3. 
Establish 
a 
wireless 
connection 
to 
the 
KMP. 
• 
Unplug 
the 
Ethernet 
cable. 
• 
Enter 
the 
wireless 
IP 
address 
of 
the 
KMP. 
• 
Click 
Connect 
to 
establish 
a 
wireless 
connection 
to 
the 
KMP. 
Fig. 
4-15: 
Wireless 
connection 
to 
the 
KMP 


4. 
Check 
the 
hardware. 
Refer 
to 
(>>> 
5.3 
"Hardware 
check" 
Page 
34) 
for 
more 
information. 
20/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 21 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
4-16: 
Hardware 
Check 


5. 
Configure 
the 
communication 
between 
the 
KMP 
and 
the 
fleet 
manager. 
If 
a 
fleet 
manager 
is 
not 
set 
up 
yet, 
skip 
this 
step 
and 
finish 
this 
configuration 
later. 
Refer 
to 
(>>> 
5.4 
"Fleet 
manager 
configuration" 
Page 
36) 
for 
more 
information. 
Graphical 
user 
interface 


Fig. 
4-17: 
Fleet 
Manager 
communication 
configuration 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
21/190

<!-- export-segment: 22 -->

KUKA.AMR 
Suite 
2.4 


Graphical 
user 
interface

6. 
Configure 
parameters 
including 
time 
synchronization, 
power 
management, 
speaker, 
and 
QR 
Code 
type. 
Refer 
to 


•(>>> 
5.5 
"Time 
synchronization" 
Page 
39) 
•(>>> 
5.6 
"Power 
management" 
Page 
41) 
•(>>> 
5.7 
"Speaker 
language 
and 
volume" 
Page 
42) 
•(>>> 
5.11 
"QR 
code 
type" 
Page 
54) 
Fig. 
4-18: 
Parameter 
configuration 


4.7.2 
Quick 
demonstration 
The 
Quick 
Demonstration 
wizard 
guides 
the 
user 
to 
configure 
the 
wireless 
network, 
the 
KMP 
parameters, 
create 
a 
map, 
and 
conduct 
a 
test 
run 
without 
a 
fleet 
manager. 


1. 
Select 
Quick 
Demonstrate 
in 
the 
drop-down 
menu 
list. 
Fig. 
4-19: 
Quick 
Demonstrate 
wizard 


2. 
Configure 
the 
wireless 
network. 
• 
Follow 
the 
steps 
on 
the 
page 
to 
establish 
a 
wired 
connection 
to 
the 
KMP. 
Refer 
to 
(>>> 
5.1 
"Establishing 
a 
wired 
connection" 
Page 
29). 


22/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 23 -->

KUKA.AMR 
Suite 
2.4 


Then, 
click 
Next. 



Fig.4-20:Wiredconnectionsetup

•Referto(>>>5.2"Wirelessnetworkconfiguration"Page30)to
configureWIFIor5G.
Then,clickNext.


Fig. 
4-21: 
Configuring 
WIFI 
and 
5G 


• 
Establish 
a 
wireless 
connection 
to 
the 
KMP. 
1. 
Unplug 
the 
Ethernet 
cable. 
2. 
Enter 
the 
wireless 
IP 
address 
of 
the 
KMP. 
3. 
Click 
Connect 
to 
establish 
a 
wireless 
connection 
to 
the 
KMP. 
4. 
Click 
Next. 
Graphical 
user 
interface 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
23/190

<!-- export-segment: 24 -->

KUKA.AMR 
Suite 
2.4 


Graphical 
user 
interface 



Fig. 
4-22: 
Establishing 
wireless 
connection 
to 
the 
KMP 


3. 
Check 
hardware. 
• 
Click 
the 
One-click 
Diagnose 
button. 
• 
Wait 
for 
the 
diagnosis 
to 
complete 
and 
the 
report 
to 
be 
generated, 
and 
select 
a 
local 
path 
to 
save 
the 
report. 
• 
Click 
Next. 
Fig. 
4-23: 
One-click 
Diagnose 


4. 
Configure 
parameters. 
• 
(Optional) 
Configure 
parameters 
including: 
time 
synchronization 
(>>> 
5.5 
"Time 
synchronization" 
Page 
39), 
power 
management 
(>>> 
5.6 
"Power 
management" 
Page 
41), 
speaker 
(>>> 
5.7 
"Speaker 
language 
and 
volume" 
Page 
42), 
and 
QR 
Code 
type 
(>>> 
5.11 
"QR 
code 
type" 
Page 
54). 
• 
Click 
Skip. 
24/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 25 -->

KUKA.AMR 
Suite 
2.4 



Graphicaluserinterface
Fig. 
4-24: 
Time 
Synchronization 


5. 
Create 
a 
map. 
• 
Create 
and 
edit 
a 
SLAM 
map: 
1. 
Create 
a 
SLAM 
map. 
(>>> 
7.1.2 
"Creating 
a 
SLAM 
map" 
Page 
70) 
2. 
(Optional) 
Preview 
and 
rotate 
the 
SLAM 
map. 
3. 
Download 
the 
created 
navigation 
map 
to 
your 
PC. 
(>>> 
7.1.5 
"Downloading 
maps 
to 
the 
PC" 
Page 
77) 
4. 
Edit 
the 
map 
and 
save 
it 
to 
the 
PC. 
(>>> 
7.1.7 
"Cleaning 
and 
editing 
a 
map" 
Page 
79) 
5. 
Click 
Next. 
• 
Create 
a 
business 
map 
and 
bind 
it 
to 
a 
navigation 
map. 
1. 
Open 
NavMap 
tab 
page. 
Click 
Open 
to 
open 
the 
edited 
navigation 
map. 
2. 
(Optional) 
Open 
ObstacleAvoidance 
tab 
page. 
Click 
Open 
to 
open 
a 
local 
obstacle 
avoidance 
strategy 
file. 
‒If 
an 
edge 
needs 
to 
be 
configured 
with 
a 
special 
obstacle 
avoidance 
strategy, 
an 
obstacle 
avoidance 
strategy 
file, 
including 
this 
strategy, 
must 
be 
opened. 


‒If 
no 
obstacle 
avoidance 
strategy 
file 
is 
opened, 
the 
default 
strategies 
of 
all 
the 
edges 
are 
used. 


3. 
Open 
the 
BusinessMap 
tab 
page. 
Click 
Open 
to 
open 
a 
local 
business 
map, 
or 
create 
a 
new 
business 
map. 
• 
To 
edit 
the 
business 
map: 
‒Click 
, 
then 
click 
on 
the 
map 
to 
create 
a 
node. 


‒Click 
, 
then 
click 
two 
points 
on 
the 
map 
or 
select 
two 
nodes 
on 
the 
map 
in 
sequence 
to 
create 
a 
single-
directional 
edge. 


‒Click 
, 
then 
click 
two 
points 
on 
the 
map 
or 
select 
two 
nodes 
on 
the 
map 
in 
sequence 
to 
create 
a 
bi-directional 
edge. 


‒Click 
to 
restore 
the 
mouse 
to 
selection 
mode. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
25/190

<!-- export-segment: 26 -->

KUKA.AMR 
Suite 
2.4 


Graphical 
user 
interface

‒Right-click 
a 
node 
or 
an 
edge 
to 
edit 
its 
attributes 
in 
the 
pop-up 
window. 


‒Select 
a 
node, 
click 
DeleteItem 
button 
to 
delete 
the 
node 
and 
any 
edges 
connected 
to 
it. 


‒Select 
an 
edge, 
click 
DeleteItem 
button 
to 
delete 
the 
edge. 



Fig.4-25:Editingthebusinessmap

4.(Optional)Tosavethechangedornewlycreatedbusinessmap,clicktheSavebutton,selectthelocalpathandsavethemap.ClickingOKonthepromptbindsthebusinessmaptotheopenednavigationmap,uploadsthelinkedmapstothese-
lectedKMP,andactivatesthelinkedmaps.
Fig. 
4-26: 
Confirming 
linking 
of 
maps 



Fig. 
4-27: 
Confirming 
uploading 
maps 
to 
AMR 


26/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 27 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
4-28: 
Map 
uploading 
succeeded 



Fig. 
4-29: 
Confirming 
map 
activation 


5. 
Click 
Next. 
• 
Initialize 
the 
location 
of 
the 
KMP 
and 
click 
Next.(>>> 
7.2 
"Localizing 
the 
KMP 
on 
a 
SLAM 
map" 
Page 
88) 
Fig. 
4-30: 
Initializing 
the 
location 


6. 
Schedule 
tasks 
• 
Open 
the 
AMR 
tab 
page. 
Click 
the 
Activate 
KS 
Scheduling 
button. 
Graphical 
user 
interface 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
27/190

<!-- export-segment: 28 -->

KUKA.AMR 
Suite 
2.4 


Graphical 
user 
interface 



Fig. 
4-31: 
Scheduling 
tasks 


• 
Click 
the 
Entry 
button. 
A 
KMP 
icon 
appears 
on 
the 
map. 
• 
Manually 
move 
the 
KMP 
to 
a 
nearby 
node. 
• 
Open 
the 
Move 
tab 
page, 
click 
a 
target 
node 
on 
the 
map, 
and 
click 
the 
Execute 
button 
to 
assign 
a 
move 
task 
to 
the 
KMP. 
Fig. 
4-32: 
Assigning 
a 
move 
task 


28/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 29 -->

KUKA.AMR 
Suite 
2.4 


5 
Configuration 


5.1 
Establishing 
a 
wired 
connection 
For 
the 
initial 
network 
configuration, 
the 
user 
must 
establish 
a 
wired 
connection 
to 
the 
KMP. 
The 
latter’s 
static 
wired 
IP 
address 
is 
101.101.2.15. 
This 
enables 
a 
wired 
link 
to 
the 
PC 
with 
KUKA.AMR 
Suite. 
Refer 
to 
the 
KMP’s 
documentation 
to 
locate 
the 
Ethernet 
port 
on 
the 
KMP. 


Procedure 


1. 
Connect 
the 
PC 
to 
the 
KMP 
using 
an 
Ethernet 
cable. 
2. 
Set 
up 
the 
Ethernet 
connection 
on 
PC. 
• 
Go 
to 
the 
computer’s 
“Network 
& 
Internet” 
settings. 
• 
Click 
the 
Change 
adapter 
options 
button. 
• 
Right-click 
the 
Ethernet 
button 
and 
select 
Properties. 
• 
Double-click 
Internet 
Protocol 
Version 
4 
(TCP/IPv4). 
Fig. 
5-1: 
Setting 
up 
the 
Ethernet 
connection 
on 
PC 


• 
Manually 
configure 
the 
IP 
address 
as 
101.101.2.16 
and 
the 
subnet 
mask 
as 
255.255.255.0, 
and 
click 
OK. 
Configuration 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
29/190

<!-- export-segment: 30 -->

KUKA.AMR 
Suite 
2.4 


Configuration 



Fig. 
5-2: 
Configuring 
the 
PC 
IP 
address 


3. 
In 
KUKA.AMR 
Suite, 
type 
in 
the 
wired 
IP 
address 
of 
the 
KMP 
(101.101.2.15), 
and 
Click 
AddIP. 
The 
KMP 
is 
added 
to 
the 
KMP 
list, 
and 
its 
operating 
mode 
is 
displayed. 
Fig. 
5-3: 
Adding 
the 
KMP 
to 
the 
list 


5.2 
Wireless 
network 
configuration 


Before 
the 
KMP 
can 
be 
used 
in 
production, 
its 
wireless 
network 
connection 
must 
be 
configured. 
All 
KMPs 
support 
WIFI. 
Some 
variants 
also 
support 
5G 
connections. 
KMPs 
that 
support 
5G 
connection 
have 
“5G” 
label 
in 


30/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 31 -->

KUKA.AMR 
Suite 
2.4 


their 
AMR 
type 
name, 
e.g. 
KMP 
1500P-EU-1.2-DIC-5G 
diffDrive 
(see 
the 
documentation 
of 
the 
specific 
AMR 
type 
for 
details). 



Fig. 
5-4: 
WIFI 
settings 


5.2.1 
WIFI 
Precondition 


• 
A 
wired 
connection 
to 
the 
KMP 
is 
established. 
Procedure 


1. 
Connect 
to 
the 
KMP 
via 
a 
wired 
connection. 
2. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
WirelessNetwork 
and 
select 
WIFI. 
3. 
Click 
the 
Query 
button 
to 
display 
the 
current 
configuration 
information 
of 
the 
KMP. 
4. 
Select 
WIFI 
Frequency: 
Auto 
or 
5G 
(default 
is 
Auto 
mode, 
which 
includes 
the 
5G 
and 
2.4G 
frequencies. 
5. 
Connect 
the 
PC 
to 
the 
production 
WIFI 
network. 
6. 
Edit 
the 
roaming 
function, 
including 
parameters 
such 
as 
“IsOpen”, 
“Roaming 
handover 
threshold”, 
“Scanning 
frequency”, 
and 
“Roaming 
threshold”. 
In 
scenarios 
where 
multiple 
APs 
are 
deployed, 
configure 
the 
roaming 
threshold 
(RSSI 
threshold) 
of 
the 
AP 
devices 
so 
that 
they 
can 
automatically 
switch 
APs 
when 
the 
connected 
wireless 
signal 
becomes 
weak. 



Hover 
over 
the 
exclamation 
marks 
to 
view 
related 
tooltips. 



Configuration 


Fig. 
5-5: 
Tooltips 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
31/190

<!-- export-segment: 32 -->

KUKA.AMR 
Suite 
2.4 


Configuration

7. 
Edit 
the 
SSID. 
8. 
Select 
the 
“Security 
Mode” 
based 
on 
the 
actual 
network 
encryption. 
Options 
include 
“WPA/WPA2-PSK”, 
“None”, 
and 
“WPA-EAP”. 
• 
WPA/WPA2-PSK: 
Edit 
the 
“Password”. 
• 
None: 
No 
password 
is 
required 
for 
the 
network 
connection. 
• 
WPA-EAP: 
1. 
Select 
the 
authentication 
method, 
including 
EAP_PEAP, 
EAP_TTLS 
and 
EAP_TL. 
2. 
Upload 
the 
authentication 
file 
according 
to 
the 
authentication 
method: 
• 
EAP_PEAP: 
No 
authentication 
file 
needs 
to 
be 
uploaded. 
• 
EAP_TTLS: 
The 
“CA 
certificate” 
must 
be 
uploaded. 
• 
EAP_TLS: 
The 
“CA 
certificate”, 
“User 
certificate”, 
and 
“private_
key” 
must 
be 
uploaded. 
‒Click 
the 
Select 
button 
to 
choose 
the 
local 
authentication 
file, 
then 
click 
the 
Upload 
button. 


This 
only 
needs 
to 
be 
done 
once. 
The 
authentication 
file 
must 
be 
obtained 
from 
the 
plant 
IT 
department. 


3. 
Edit 
Identity 
based 
on 
the 
authentication 
method: 
• 
EAP_PEAP: 
Edit 
the 
“Identity” 
field 
and 
the 
password. 
• 
EAP_TTLS: 
Edit 
the 
“Identity”, 
“CA 
certificate”, 
“private_
key_password”, 
“Phase 
2 
authentication”, 
and 
“anonymous_
identity” 
fields 
and 
the 
password. 
• 
EAP_TLS: 
Edit 
the 
“Identity”, 
“CA 
certificate”, 
“User 
certificate”, 
“private_key”, 
“private_key_password” 
fields 
and 
the 
password. 
Fig. 
5-6: 
WPA-EAP 
settings 


9. 
Configure 
IP, 
gateway, 
mask, 
DHCP 
mode, 
etc. 
• 
Manually 
edit 
“DeviceIP”, 
“IPGateway”, 
“IPMask” 
information, 
or 
directly 
check 
“DHCP(Automatic 
Acquisition)” 
to 
automatically 
obtain 
an 
available 
IP 
address. 
• 
Select 
whether 
to 
enable 
“DHCP 
Mode” 
as 
needed. 
32/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 33 -->

KUKA.AMR 
Suite 
2.4 


Configuration
Fig. 
5-7: 
IP 
and 
DHCP 
settings 


10. 
Click 
the 
Set 
button. 
11. 
Restart 
the 
KMP. 
If, 
after 
completing 
the 
settings, 
a 
pop-up 
window 
continuously 
displays 
“connecting,” 
it 
can 
be 
closed. 
Then, 
a 
local 
PC 
can 
be 
used 
to 
ping 
the 
KMP's 
wireless 
IP 
address 
to 
determine 
if 
the 
settings 
were 
successful. 


5.2.2 
5G 


Precondition 


• 
The 
KMP 
supports 
5G 
connection. 
• 
A 
SIM 
card 
is 
inserted 
in 
the 
KMP. 
• 
A 
wired 
connection 
is 
established 
with 
the 
KMP. 
Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
WirelessNetwork 
and 
select 
5G. 
2. 
Fill 
out 
the 
5G 
configuration 
settings 
in 
KUKA.AMR 
Suite. 
3. 
Select 
Set. 
KUKA.AMR 
Suite 
will 
finish 
the 
5G 
configuration. 
If 
the 
configuration 
is 
successful, 
the 
IP 
address 
is 
displayed 
in 
the 
DeviceIP 
text 
field, 
and 
the 
mask 
is 
displayed 
in 
the 
IPMask 
text 
field. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
33/190

<!-- export-segment: 34 -->

KUKA.AMR 
Suite 
2.4 


Configuration 



Fig. 
5-8: 
5G 
settings 


5.3 
Hardware 
check 
Before 
configuring 
the 
KMP 
and 
mapping 
the 
environment, 
a 
hardware 
check 
should 
be 
conducted 
to 
ensure 
the 
KMP’s 
integrity. 


Precondition 


• 
A 
wired 
or 
wireless 
connection 
to 
the 
KMP 
is 
established. 
• 
The 
KMP 
is 
in 
DebugMode. 
Procedure 


• 
Browse 
to 
BaseInfo 
> 
Status 
> 
ProductionDiagnose. 
Fig. 
5-9: 
Hardware 
check 
interface 


34/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 35 -->

KUKA.AMR 
Suite 
2.4 


Item 
Description 
Notes 
AMR 
Type 
Click 
the 
get 
amr 
type 
button 
. 
The 
KMP 
type 
is 
displayed 
. 
KUKA.AMR 
OS 
Click 
the 
Diagnose 
button 
. 
Version 
The 
version 
of 
each 
module 
of 
KUKA.AMR 
OS 
is 
displayed 
. 
KUKA.AMR 
OS 
includes 
the 
following 
modules: 
‒Rootfs: 
Root 
file 
system. 
‒Navigation: 
KMP 
navigation 
system. 
‒Controller 
Module: 
This 
program 
that 
controls 
the 
peripheral 
equipment. 
‒IOBoard: 
This 
module 
communicates 
with 
the 
peripheral 
equipment. 
Sensors 
Click 
the 
Diagnose 
button 
. 
The 
status 
of 
the 
KMP’s 
sensors 
is 
displayed 
. 
A 
green 
checkmark 
indicates 
that 
the 
sensor 
is 
in 
a 
good 
working 
condition. 
A 
red 
cross 
mark 
indicates 
that 
the 
sensor 
is 
in 
a 
faulty 
state. 
If 
a 
sensor 
is 
in 
a 
faulty 
state, 
contact 
KUKA 
support. 
Hardware 
Initialization 
Click 
the 
Diagnose 
button 
. 
The 
KMP 
will 
perform 
the 
hardware 
initialization 
procedure. 
i. 
The 
selected 
KMP 
must 
be 
in 
Debug-
Mode. 
A 
green 
checkmark 
indicates 
that 
the 
ii. 
Ensure 
there 
corresponding 
device 
is 
initialized 
successfully. 
is 
no 
safety-
related 
error. 
A 
red 
cross 
mark 
indicates 
that 
the 
device 
fails 
to 
Refer 
to 
initialize. 
In 
this 
case, 
repeat 
the 
initialization 
process. 
If 
(>>> 
11.1.1 
" 
failure 
persists, 
contact 
KUKA 
support. 
Controller 
status" 
Page 
167) 
and 
(>>> 
11.1.2 
" 
KUKA.AMR 
OS 
control 
module 
message 
codes" 
Page 
169). 


Configuration 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
35/190

<!-- export-segment: 36 -->

KUKA.AMR 
Suite 
2.4 


Configuration

Item 


Calibration 


Description 


Notes 


Click 
the 
Query 
button 
of 
each 
item 
to 
check 
its 
last 
calibration 
time. 


A 
green 
checkmark 
and 
displayed 
calibration 
time 
indicate 
that 
the 
corresponding 
device 
is 
properly 
calibrated. 


A 
red 
cross 
mark 
indicates 
that 
the 
device 
is 
not 
calibrated. 
In 
this 
case 
contact 
KUKA 
support. 


5.4 
Fleet 
manager 
configuration 
KUKA 
KMPs 
can 
be 
managed 
by 
KUKA.AMR 
Fleet, 
the 
CarryManager 
(CM) 
fleet 
manager 
from 
Swisslog, 
or 
any 
other 
fleet 
manager 
that 
supports 
the 
VDA50/50 
protocol. 


5.4.1 
KUKA.AMR 
Fleet 
configuration 
Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
Platform 
and 
select 
Proprietary 
Protocol. 
Fig. 
5-10: 
KUKA.AMR 
Fleet 
configuration 


2. 
Press 
Query 
to 
load 
the 
current 
configuration. 
3. 
Add 
or 
modify 
the 
required 
data 
as 
specified 
in 
the 
following 
table. 
36/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 37 -->

KUKA.AMR 
Suite 
2.4 


Item 
Description 
Notes 
Device 
Number 
The 
KMP 
ID. 
Min: 
1 
Max: 
4294967295 
The 
KMP 
ID 
must 
be 
unique 
within 
the 
network. 
AMR 
Model 
The 
KMP 
type. 
The 
KMP 
model 
is 
displayed 
when 
the 
Query 
button 
is 
pressed. 
It 
needs 
only 
to 
be 
changed 
in 
certain 
circumstances. 
Contact 
KUKA 
service 
if 
the 
correct 
model 
is 
not 
displayed. 
KUKA.AMR 
Fleet 
IP 
IP 
address 
of 
the 
KUKA.AMR 
Fleet 
server. 


4. 
Press 
the 
Set 
button. 
KUKA.AMR 
Suite 
applies 
the 
changes 
and 
restarts 
KUKA.AMR 
OS. 
5.4.2 
VDA5050 
configuration 



VDA5050 
is 
not 
supported 
in 
KUKA.AMR 
OS 
2.2 
or 
earlier 
versions. 


Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
Platform 
and 
select 
VDA5050. 
Fig. 
5-11: 
VDA5050 
configuration 


2. 
Press 
Query 
to 
load 
the 
current 
configuration. 
3. 
Add 
or 
modify 
the 
required 
data 
as 
specified 
in 
the 
following 
table. 
Configuration 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
37/190

<!-- export-segment: 38 -->

KUKA.AMR 
Suite 
2.4 


Configuration

Item 
Description 
Notes 
Device 
Number 
The 
KMP 
ID. 
Min: 
1 
Max: 
4294967295 
The 
KMP 
ID 
must 
be 
unique 
within 
the 
network. 
AMR 
Model 
The 
KMP 
type 
The 
KMP 
model 
is 
displayed 
when 
the 
Query 
button 
is 
pressed. 
It 
needs 
only 
be 
changed 
in 
certain 
circumstances. 
Contact 
KUKA 
service 
if 
the 
correct 
model 
is 
not 
displayed. 
URL 
URL 
of 
the 
VDA5050 
MQTT 
Broker 
Client 
ID 
MQTT 
Broker 
Client 
ID. 
Check 
Auto 
Generate 
to 
have 
the 
system 
generate 
it 
automatically 
User 
Name 
User 
name 
for 
the 
MQTT 
broker 
connection 
Password 
Password 
for 
the 
MQTT 
broker 
connection 


4. 
Press 
the 
Set 
button. 
KUKA.AMR 
Suite 
applies 
the 
changes 
and 
restarts 
KUKA.AMR 
OS. 
5. 
Press 
the 
Topic 
Settings 
button 
to 
edit 
the 
topic. 
Fig. 
5-12: 
Topic 
settings 


38/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 39 -->

KUKA.AMR 
Suite 
2.4 


5.4.3 
CarryManager 
(CM) 
configuration 
The 
CM 
protocol 
is 
available 
only 
for 
selected 
KMPs, 
e.g. 
KMP 
600CU, 
KMP 
600WCU. 
Refer 
to 
the 
KMP’s 
hardware 
documentation 
for 
details. 


Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
Platform 
and 
select 
CM. 
Fig. 
5-13: 
CarryManager 
configuration 


2. 
Press 
Query 
to 
load 
the 
current 
configuration. 
3. 
Add 
or 
modify 
the 
required 
data 
as 
specified 
in 
the 
following 
table. 
Item 
Description 
Notes 
Device 
Number 
The 
KMP 
ID. 
Min: 
1 
Max: 
4294967295 
The 
ID 
must 
be 
unique 
within 
the 
network. 
AMR 
Model 
The 
KMP 
type 
that 
the 
KMP 
log 
into 
the 
AMR 
Fleet 
Manager 
as. 
Click 
the 
Query 
button, 
and 
the 
combo 
box 
will 
be 
populated 
with 
the 
current 
AMR 
Model. 
It 
needs 
only 
to 
be 
changed 
in 
certain 
circumstances. 
Contact 
KUKA 
service 
if 
the 
correct 
model 
is 
not 
shown. 


4. 
Press 
the 
Set 
button. 
KUKA.AMR 
Suite 
applies 
the 
changes 
and 
restarts 
KUKA.AMR 
OS. 
Time 
synchronization 


This 
interface 
allows 
for 
the 
synchronization 
of 
the 
KMP 
time 
with 
the 
lo


cal 
time 
or 
an 
NTP 
server 
time. 
This 
ensures 
the 
correct 
time 
in 
the 
logs. 
The 
interface 
can 
be 
found 
under 
BaseInfo 
> 
SiteConfiguration 
> 
Timing. 


Configuration 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
39/190

<!-- export-segment: 40 -->

KUKA.AMR 
Suite 
2.4 


Configuration
Fig. 
5-14: 
Interface 
for 
time 
synchronization 


5.5.1 
Synchronization 
with 
the 
local 
time 
Procedure 


1. 
Select 
the 
local 
time 
zone 
and 
click 
the 
SetZone 
button. 
2. 
Select 
Manual 
from 
the 
Clock 
Sync 
Method 
drop-down 
box. 
3. 
Click 
the 
Set 
button. 
4. 
After 
ten 
seconds, 
click 
the 
Query 
button 
to 
check 
whether 
the 
Device 
Time 
has 
been 
synchronized. 
This 
procedure 
only 
synchronizes 
the 
local 
time 
to 
the 
KMP 
once. 


5.5.2 
Synchronization 
with 
a 
local 
NTP 
server 
Precondition 


• 
An 
NTP 
server 
is 
installed 
on 
a 
computer 
in 
the 
local 
network. 
NTP 
server 
installation 
is 
beyond 
the 
scope 
of 
this 
document. 
Procedure 


1. 
Select 
the 
local 
time 
zone 
and 
click 
the 
SetZone 
button. 
2. 
Select 
NTP 
from 
the 
Clock 
Sync 
Method 
drop-down 
box. 
3. 
Type 
in 
the 
IP 
address 
of 
NTP 
Server 
in 
the 
Server 
IP 
drop-down 
box. 
4. 
Click 
the 
Set 
button. 
5. 
After 
ten 
seconds, 
click 
the 
Query 
button 
to 
check 
whether 
the 
Device 
Time 
has 
been 
synchronized. 
5.5.3 
Synchronization 
with 
a 
public 
NTP 
server 
Precondition 


• 
The 
AMR 
is 
connected 
to 
the 
Internet. 
40/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 41 -->

KUKA.AMR 
Suite 
2.4 


Procedure 


1. 
Select 
the 
local 
time 
zone 
and 
click 
the 
SetZone 
button. 
2. 
Select 
NTP 
from 
the 
Clock 
Sync 
Method 
drop-down 
box. 
3. 
Select 
Public 
NTP 
Server 
from 
the 
Server 
IP 
drop-down 
box. 
4. 
Click 
the 
Set 
button. 
5. 
After 
ten 
seconds, 
click 
the 
Query 
button 
to 
check 
whether 
the 
Device 
Time 
has 
been 
synchronized. 
5.6 
Power 
management 
5.6.1 
Battery 
power 
cut-off 
KMP 
battery 
strategy 


• 
Charging 
is 
managed 
by 
the 
fleet 
manager. 
Several 
types 
of 
battery 
charging 
strategies 
can 
be 
set 
in 
KUKA.AMR 
Fleet. 
• 
When 
the 
battery 
level 
is 
at 
20% 
the 
KMP’s 
speed 
is 
limited 
to 
0.5m/s. 
• 
When 
the 
battery 
level 
is 
at 
10%, 
a 
fatal 
error 
is 
reported. 
The 
KMP 
cannot 
be 
commanded 
or 
jogged. 
However, 
the 
peripherals 
are 
still 
powered. 
• 
When 
the 
KMP 
battery 
is 
at 
the 
power 
cut-off 
level, 
the 
battery 
is 
switched 
off. 
This 
cut-off 
level 
is 
configurable 
by 
the 
user. 
Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
ShutDownPower. 
Fig. 
5-15: 
Configuration 
of 
power 
cut-off 
level 


2. 
Use 
the 
slider 
to 
set 
the 
power 
cut-off 
level. 
3. 
Click 
the 
Set 
button. 
4. 
Restart 
the 
KMP. 
5.6.2 
Sleep 
mode 
The 
KMP 
automatically 
enters 
the 
sleep 
mode 
if 
it 
remains 
idle 
for 
the 
user 
specified 
period. 
This 
is 
to 
consume 
less 
power. 
The 
KMP 
automatically 
exits 
the 
sleep 
mode 
when 
it 
receives 
a 
new 
task 
from 
the 
fleet 
manager 
or 
when 
the 
user 
interacts 
with 
it 
using 
the 
panel 
on 
the 
KMP. 


Configuration 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
41/190

<!-- export-segment: 42 -->

Configuration 


KUKA.AMR 
Suite 
2.4 


Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
SleepMode. 
Fig. 
5-16: 
Sleep 
mode 
configuration 


2. 
Type 
the 
sleep 
mode 
time. 
3. 
Click 
the 
Set 
button. 
4. 
Restart 
the 
KMP. 
5.7 
Speaker 
language 
and 
volume 
The 
user 
can 
set 
the 
KMP’s 
speaker 
language 
and 
default 
volume. 
Specific 
volumes 
for 
graph 
edges 
can 
still 
be 
set 
through 
KUKA.AMR 
Fleet. 


Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
Speaker. 
Fig. 
5-17: 
Speaker 
configuration 


42/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 43 -->

KUKA.AMR 
Suite 
2.4 


2. 
Choose 
the 
speaker 
settings. 
3. 
Click 
the 
Set 
button. 
4. 
Restart 
the 
KMP. 
Obstacle 
avoidance 


The 
obstacle 
avoidance 
configuration 
interface 
allows 
the 
user 
to 
set 
the 
invalid 
(ignored) 
area, 
the 
rotation 
safety 
field, 
the 
Z-axis 
detection 
range 
and 
the 
safety 
field 
for 
specific 
scenarios. 
It 
is 
designed 
for 
the 
KUKA.AMR 
OS 
obstacle 
detection 
module, 
not 
the 
safety 
PLC. 


The 
obstacle 
avoidance 
configuration 
interface 
is 
available 
in 
KUKA.AMR 
OS 
2.3.2.x 
and 
later. 



Fig. 
5-18: 
Obstacle 
avoidance 
interface 


Obstacle 
detection 
concepts 


The 
following 
obstacle 
detection 
concepts 
are 
considered: 


• 
The 
obstacle 
detection 
zone, 
including 
deceleration 
zones 
of 
different 
levels 
and 
lower 
and 
upper 
height 
limits. 
‒The 
KMP 
detects 
obstacles 
within 
the 
obstacle 
detection 
zone. 
If 
an 
obstacle 
is 
in 
the 
deceleration 
zone, 
the 
KMP 
limits 
its 
speed. 
If 
an 
obstacle 
is 
in 
the 
safety 
zone, 
the 
KMP 
stops. 


‒The 
3D 
camera 
only 
detects 
obstacles 
within 
the 
height 
detection 
range. 



Configuration 


Fig. 
5-19: 
Obstacle 
detection 
zone 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
43/190

<!-- export-segment: 44 -->

KUKA.AMR 
Suite 
2.4 


Configuration 



Fig. 
5-20: 
Lower 
and 
upper 
height 
limits 


• 
Safety 
field. 
‒When 
the 
payload 
plate 
is 
not 
lifted, 
the 
rectangular 
safety 
field 
uses 
the 
KMP’s 
contour 
as 
the 
reference, 
extending 
to 
the 
front, 
back, 
left 
and 
right 
side 
for 
a 
specified 
distance. 



Fig. 
5-21: 
Safety 
field 
when 
the 
payload 
plate 
is 
not 
lifted 


‒When 
the 
payload 
plate 
is 
lifted, 
the 
rectangular 
safety 
field 
uses 
the 
rack's 
contour 
as 
the 
reference, 
extending 
to 
the 
front, 
back, 
left 
and 
right 
side 
for 
a 
specified 
distance. 


44/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 45 -->

KUKA.AMR 
Suite 
2.4 


Configuration
Fig. 
5-22: 
Safety 
field 
when 
the 
payload 
plate 
is 
lifted 


• 
Invalid 
(ignored) 
area 
expansion 
offset. 
The 
KUKA.AMR 
OS 
obstacle 
detection 
module 
ignores 
obstacles 
in 
this 
area. 
‒When 
the 
payload 
plate 
is 
not 
lifted, 
the 
invalid 
area 
is 
the 
KMP’s 
rectangular 
contour. 



Fig. 
5-23: 
Invalid 
(ignored) 
area 
when 
the 
payload 
plate 
is 
not 
lifted 


‒When 
the 
payload 
plate 
is 
lifted, 
the 
invalid 
area 
uses 
the 
rack's 
contour 
as 
the 
reference, 
extending 
an 
offset 
in 
all 
directions. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
45/190

<!-- export-segment: 46 -->

KUKA.AMR 
Suite 
2.4 


Configuration 



Fig. 
5-24: 
Invalid 
(ignored) 
area 
when 
the 
payload 
plate 
is 
lifted 


• 
Rotation 
safe 
area 
expansion 
offset. 
‒The 
radius 
of 
the 
rotation 
safe 
area 
is 
the 
diagonal 
side 
length 
of 
an 
expanded 
rectangular 
contour 
of 
the 
KMP 



Fig. 
5-25: 
Rotation 
safety 
field 
when 
the 
payload 
plate 
is 
lifted 


46/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 47 -->

KUKA.AMR 
Suite 
2.4 


Configuration
Fig. 
5-26: 
Rotation 
safety 
field 
when 
the 
payload 
plate 
is 
not 
lifted 


• 
Upper 
and 
lower 
limits 
of 
the 
Z-axis 
detection 
range 
and 
safety 
field 
in 
specific 
scenarios. 
‒In 
scenarios 
like 
moving 
into 
or 
moving 
out 
of 
a 
rack, 
getting 
in 
and 
off 
an 
elevator, 
and 
charging, 
specific 
configuration 
parameters 
are 
needed. 


KUKA.AMR 
Suite 
uses 
the 
number 
-99999 
to 
designate 
the 
default 
value 
used 
by 
the 
system. 
Entering 
-99999 
in 
a 
field 
instructs 
KUKA.AMR 
Suite 
to 
use 
the 
current 
value. 



Fig. 
5-27: 
Parameter 
setting 
warning 


Item 


Description 


Default 
With 


When 
the 
payload 
plate 
is 
lifted, 
the 
invalid 
area 
uses 
the 
rack's 
contour 
Load 
Invalid 


as 
the 
reference, 
extending 
an 
offset 
in 
all 
directions. 
Area 
Expanding 


Refer 
to 
(>>> 
Fig. 
5-24).

Offset 
Leave 
Holder 


When 
the 
KMP 
moves 
out 
of 
a 
holder, 
while 
lifting 
a 
rack, 
the 
invalid 
area 
With 
Load 
Inva


uses 
the 
rack's 
contour 
as 
the 
reference, 
extending 
an 
offset 
in 
X+ 
and 
X-
lid 
Area 
Expand-

directions. 
ing 
Offset 
X 


Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
47/190

<!-- export-segment: 48 -->

KUKA.AMR 
Suite 
2.4 


Configuration

Item 


Leave 
Holder 
With 
Load 
Invalid 
Area 
Expanding 
Offset 
Y 


Detect 
Range 
Z 
Max 


Detect 
Range 
Z 
Min 


Safety 
Distance 
X 


Safety 
Distance 
Y 


Rotate 
Z 
Max 


Rotate 
Z 
Min 


Rotate 
Safe 
Area 
Offset 


Access 
Container 
Z 
Max 


Access 
Container 
Z 
Min 


Access 
Container 
X 


Access 
Container 
Y 


Access 
Elevator 
Z 
Max 


Access 
Elevator 
Z 
Min 


Access 
Elevator 
X 


Access 
Elevator 
Y 


Enter 
Holder 
Without 
Load 
Z 
Max 


Description 


When 
the 
KMP 
moves 
out 
of 
a 
holder, 
while 
lifting 
a 
rack, 
the 
invalid 
area 
uses 
the 
rack's 
contour 
as 
the 
reference, 
extending 
an 
offset 
in 
Y+ 
and 
Y-
directions. 


Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
Default 
value 
of 
the 
upper 
limit 
of 
Z-axis 
detection 
range. 


Default 
value 
of 
the 
lower 
limit 
of 
Z-axis 
detection 
range. 


Default 
value 
of 
front 
and 
back 
safety 
distance 
in 
figures 
(>>> 
Fig. 
5-21) 
and 
(>>> 
Fig. 
5-22). 


Default 
value 
of 
left 
and 
right 
safety 
distance 
in 
figures 
(>>> 
Fig. 
5-21) 
and 
(>>> 
Fig. 
5-22). 


Upper 
limit 
of 
Z-axis 
detection 
range 
during 
rotation. 


Lower 
limit 
of 
Z-axis 
detection 
range 
during 
rotation. 


Refer 
to 
figures 
(>>> 
Fig. 
5-26) 
and 
(>>> 
Fig. 
5-25). 


Upper 
limit 
of 
Z-axis 
detection 
range 
when 
entering 
or 
leaving 
a 
rack. 


Lower 
limit 
of 
Z-axis 
detection 
range 
when 
entering 
or 
leaving 
a 
rack. 


“Safety 
Distance 
X” 
when 
entering 
or 
leaving 
a 
rack. 


“Safety 
Distance 
Y” 
when 
entering 
or 
leaving 
a 
rack. 


Upper 
limit 
of 
Z-axis 
detection 
range 
when 
entering 
or 
leaving 
an 
elevator. 


Lower 
limit 
of 
Z-axis 
detection 
range 
when 
entering 
or 
leaving 
an 
elevator. 


“Safety 
Distance 
X” 
when 
entering 
or 
leaving 
an 
elevator. 


“Safety 
Distance 
Y” 
when 
entering 
or 
leaving 
an 
elevator. 


For 
KUKA.AMR 
OS 
2.3, 
for 
KUKA.AMR 
OS 
V2.3.6 
or 
earlier; 
For 
KUKA.AMR 
OS 
2.4, 
for 
KUKA.AMR 
OS 
V2.4.0 
and 
V2.4.1: 


• 
Upper 
limit 
of 
Z-axis 
detection 
range 
when 
entering 
or 
leaving 
a 
holder 
without 
a 
load. 
• 
Note: 
When 
the 
KMP 
enters 
or 
leaves 
a 
holder 
with 
load, 
the 
upper 
limit 
of 
Z-axis 
detection 
range 
is 
same 
with 
“Detect 
Range 
Z 
Max”. 
For 
KUKA.AMR 
OS 
2.3, 
for 
KUKA.AMR 
OS 
V2.3.7 
or 
later; 
For 
KUKA.AMR 
OS 
2.4, 
for 
KUKA.AMR 
OS 
V2.4.2 
or 
later: 


• 
Upper 
limit 
of 
Z-axis 
detection 
range 
when 
entering 
holder 
without 
load. 
48/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 49 -->

KUKA.AMR 
Suite 
2.4 


Item 


Enter 
Holder 
Without 
Load 
Z 
Min 


Enter 
Holder 
Without 
Load 
X 


Enter 
Holder 
Without 
Load 
Y 


Leave 
Holder 
Without 
Load 
Z 
Max 


Leave 
Holder 
Without 
Load 
Z 
Min 


Leave 
Holder 
Without 
Load 
X 


Leave 
Holder 
Without 
Load 
Y 


Enter 
Holder 
With 
Load 
Z 
Max 


Description 


For 
KUKA.AMR 
OS 
2.3, 
for 
KUKA.AMR 
OS 
V2.3.6 
or 
earlier; 
For 
KUKA.AMR 
OS 
2.4, 
for 
KUKA.AMR 
OS 
V2.4.0 
and 
V2.4.1: 


• 
Lower 
limit 
of 
Z-axis 
detection 
range 
when 
entering 
or 
leaving 
holder, 
with 
or 
without 
load. 
For 
KUKA.AMR 
OS 
2.3, 
for 
KUKA.AMR 
OS 
V2.3.7 
or 
later; 
For 
KUKA.AMR 
OS 
2.4, 
for 
KUKA.AMR 
OS 
V2.4.2 
or 
later: 


• 
Lower 
limit 
of 
Z-axis 
detection 
range 
when 
entering 
holder 
without 
load. 
For 
KUKA.AMR 
OS 
2.3, 
for 
KUKA.AMR 
OS 
V2.3.6 
or 
earlier; 
For 
KUKA.AMR 
OS 
2.4, 
for 
KUKA.AMR 
OS 
V2.4.0 
and 
V2.4.1: 


• 
“Safety 
Distance 
X” 
when 
entering 
or 
leaving 
holder, 
with 
or 
without 
load. 
For 
KUKA.AMR 
OS 
2.3, 
for 
KUKA.AMR 
OS 
V2.3.7 
or 
later; 
For 
KUKA.AMR 
OS 
2.4, 
for 
KUKA.AMR 
OS 
V2.4.2 
or 
later: 


• 
“Safety 
Distance 
X” 
when 
entering 
holder 
without 
load. 
For 
KUKA.AMR 
OS 
2.3, 
for 
KUKA.AMR 
OS 
V2.3.6 
or 
earlier; 
For 
KUKA.AMR 
OS 
2.4, 
for 
KUKA.AMR 
OS 
V2.4.0 
and 
V2.4.1: 


• 
“Safety 
Distance 
Y” 
when 
entering 
or 
leaving 
holder, 
with 
or 
without 
a 
load. 
For 
KUKA.AMR 
OS 
2.3, 
for 
KUKA.AMR 
OS 
V2.3.7 
or 
later; 
For 
KUKA.AMR 
OS 
2.4, 
for 
KUKA.AMR 
OS 
V2.4.2 
or 
later: 


• 
“Safety 
Distance 
Y” 
when 
entering 
a 
holder 
without 
load. 
Upper 
limit 
of 
Z-axis 
detection 
range 
when 
leaving 
holder 
without 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
Lower 
limit 
of 
Z-axis 
detection 
range 
when 
leaving 
holder 
without 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
“Safety 
Distance 
X” 
when 
leaving 
holder 
without 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
“Safety 
Distance 
Y” 
when 
leaving 
holder 
without 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
Upper 
limit 
of 
Z-axis 
detection 
range 
when 
entering 
a 
holder 
with 
load. 
Note: 
• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
Configuration 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
49/190

<!-- export-segment: 50 -->

KUKA.AMR 
Suite 
2.4 


Configuration

Item 


Enter 
Holder 
With 
Load 
Z 
Min 


Enter 
Holder 
With 
Load 
X 


Enter 
Holder 
With 
Load 
Y 


Leave 
Holder 
With 
Load 
Z 
Max 


Leave 
Holder 
With 
Load 
Z 
Min 


Leave 
Holder 
With 
Load 
X 


Leave 
Holder 
With 
Load 
Y 


Servo 
Charge 
Z 
Max 


Servo 
Charge 
Z 
Min 


Description 


Lower 
limit 
of 
Z-axis 
detection 
range 
when 
entering 
holder 
with 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
“Safety 
Distance 
X” 
when 
entering 
a 
holder 
with 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
“Safety 
Distance 
Y” 
when 
entering 
a 
holder 
with 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
Upper 
limit 
of 
Z-axis 
detection 
range 
when 
leaving 
holder 
with 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
Lower 
limit 
of 
Z-axis 
detection 
range 
when 
leaving 
holder 
with 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
“Safety 
Distance 
X” 
when 
leaving 
holder 
with 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
“Safety 
Distance 
Y” 
when 
leaving 
holder 
with 
load. 
Note: 


• 
For 
KUKA.AMR 
OS 
2.3, 
supported 
from 
KUKA.AMR 
OS 
V2.3.7.HF1 
• 
For 
KUKA.AMR 
OS 
2.4, 
supported 
from 
KUKA.AMR 
OS 
V2.4.2 
Upper 
limit 
of 
Z-axis 
detection 
range 
when 
moving 
from 
Charge 
Enter 
Node 
to 
Pre-Charging 
Point. 


Recommended 
default 
is 
2000mm. 
Lower 
limit 
of 
Z-axis 
detection 
range 
when 
moving 
from 
Charge 
Enter 
Node 
to 
Pre-Charging 
Point. 


Recommended 
default 
is 
-200mm. 


50/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 51 -->

KUKA.AMR 
Suite 
2.4 


Item 


Servo 
Charge 
X 


Servo 
Charge 
Y 


Enter 
Charge 
Z 
Max 


Enter 
Charge 
Z 
Min 


Enter 
Charge 
X 


Enter 
Charge 
Y 


Quit 
Charge 
Z 
Max 


Quit 
Charge 
Z 
Min 


Quit 
Charge 
X 


Quit 
Charge 
Y 


Charge 
Rotate 
Z 
Max 


Charge 
Rotate 
Z 
Min 


Description 


“Safety 
Distance 
X” 
when 
moving 
from 
Charge 
Enter 
Node 
to 
Pre-Charging 
Point. 
Recommended 
default 
is 
100mm. 


The 
pre-Charging 
Point 
is 
about 
20cm 
in 
front 
of 
the 
charger. 
If 
the 
customized 
payload 
that 
is 
fixed 
to 
the 
KMP 
exceeds 
the 
dimensions 
of 
the 
KMP, 
the 
recommended 
default 
value 
of 
parameter 
“Servo 
Charge 
X” 
is 
calculated 
according 
to 
the 
following 
formula: 


100mm 
– 
Front 
Protrusion 
Size 


• 
Front 
Protrusion 
Size: 
represents 
the 
overhang 
of 
the 
upper-mounted 
equipment 
in 
front 
of 
the 
KMP. 
“Safety 
Distance 
Y” 
when 
moving 
from 
Charge 
Enter 
Node 
to 
Pre-Charging 
Point. 


Recommended 
default 
is 
20mm. 


Upper 
limit 
of 
Z-axis 
detection 
range 
when 
docking 
to 
Charger. 


Lower 
limit 
of 
Z-axis 
detection 
range 
when 
docking 
to 
Charger. 


“Safety 
Distance 
X” 
when 
docking 
to 
Charger. 
Recommended 
default 
is 
10mm. 
If 
the 
customized 
payload, 
which 
fixed 
on 
the 
KMP 
exceeds 
the 
dimen


sions 
of 
the 
KMP, 
then 
the 
recommended 
default 
value 
of 
parameter 
“Enter 
Charge 
X” 
is 
calculated 
according 
to 
the 
following 
formula: 
10mm-1.0 
* 
Max 
(Front 
Protrusion 
Size, 
Rear 
Protrusion 
Size) 


• 
Front 
Protrusion 
Size: 
represents 
the 
overhang 
of 
the 
upper-mounted 
equipment 
in 
the 
front 
of 
the 
KMP. 
• 
Rear 
Protrusion 
Size: 
represents 
the 
overhang 
of 
the 
upper-mounted 
equipment 
behind 
the 
KMP. 
“Safety 
Distance 
Y” 
when 
docking 
to 
Charger. 
Recommended 
default 
is 
10mm. 


Upper 
limit 
of 
Z-axis 
detection 
range 
when 
leaving 
a 
Charger. 


Lower 
limit 
of 
Z-axis 
detection 
range 
when 
leaving 
Charger. 


“Safety 
Distance 
X” 
when 
leaving 
Charger. 


“Safety 
Distance 
Y” 
when 
leaving 
Charger. 


Upper 
limit 
of 
Z-axis 
detection 
range 
when 
rotating 
at 
Pre-Charging 
Point. 
Lower 
limit 
of 
Z-axis 
detection 
range 
when 
rotating 
at 
Pre-Charging 
Point. 


Configuration 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
51/190

<!-- export-segment: 52 -->

KUKA.AMR 
Suite 
2.4 


Configuration

Item 


Charge 
Rotate 
X 


Charge 
Rotate 
Y 


Procedure 


Description 


“Safety 
Distance 
X” 
when 
rotating 
at 
Pre-Charging 
Point. 
Recommended 
default 
is 
10mm. 
If 
the 
customized 
payload, 
which 
fixed 
on 
the 
KMP 
exceeds 
the 
dimen


sions 
of 
the 
KMP, 
then 
the 
recommended 
default 
value 
of 
parameter 
“Charge 
Rotate 
X” 
is 
calculated 
according 
to 
the 
following 
formula: 
10mm-1.0 
* 
Max 
(Front 
Protrusion 
Size, 
Rear 
Protrusion 
Size) 


• 
Front 
Protrusion 
Size: 
represents 
the 
overhang 
of 
the 
upper-mounted 
equipment 
in 
front 
of 
the 
KMP. 
• 
Rear 
Protrusion 
Size: 
represents 
the 
overhang 
of 
the 
upper-mounted 
equipment 
behind 
the 
KMP. 
“Safety 
Distance 
Y” 
when 
rotating 
at 
a 
Pre-Charging 
Point. 
Recommended 
default 
is 
10mm. 
If 
the 
customized 
payload, 
which 
fixed 
on 
the 
KMP 
exceeds 
the 
dimen


sions 
of 
the 
KMP, 
then 
the 
recommended 
default 
value 
of 
parameter 
“Charge 
Rotate 
Y” 
is 
calculated 
according 
to 
the 
following 
formula: 
10mm-1.0 
* 
Max 
(Left 
Protrusion 
Size, 
Right 
Protrusion 
Size) 


• 
Left 
Protrusion 
Size: 
represents 
the 
overhang 
of 
the 
upper-mounted 
equipment 
to 
the 
left 
of 
the 
KMP. 
• 
Right 
Protrusion 
Size: 
represents 
the 
overhang 
of 
the 
upper-mounted 
equipment 
to 
the 
right 
of 
the 
KMP. 
1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
ObstacleAvoidance. 
2. 
Select 
the 
KMP 
and 
set 
it 
to 
DebugMode. 
3. 
Click 
the 
Query 
button 
to 
display 
the 
current 
configuration. 
4. 
Edit 
the 
settings 
as 
needed. 
• 
An 
error 
is 
issued 
when 
attempting 
to 
change 
a 
parameter 
that 
is 
not 
supported 
by 
the 
currently 
used 
KUKA.AMR 
OS 
version. 
5. 
Click 
the 
Set 
button. 
5.9 
Behavior 
Behavior 
settings 
are 
parameters 
used 
to 
configure 
certain 
business 
logic 
related 
to 
robot 
motion 
in 
KUKA.AMR 
OS. 


52/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 53 -->

KUKA.AMR 
Suite 
2.4 


Configuration
Fig. 
5-28: 
Behavior 
interface 


Item 


Stop 
AMR 
In 
Next 
Node 
When 
Mission 
Canceled 


Procedure 


Description 


Yes: 


When 
the 
fleet 
manager, 
whether 
KUKA.AMR 
Fleet 
or 
third-party 
fleet 
manager, 
schedules 
a 
KMP 
to 
perform 
a 
task 
and 
the 
task 
is 
canceled, 
the 
KMP 
will 
stop 
at 
the 
subsequent 
node. 


No: 


When 
the 
fleet 
manager 
schedules 
a 
KMP 
to 
perform 
a 
task 
and 
the 
task 
is 
canceled, 
the 
KMP 
will 
decelerate 
and 
stop, 
but 
not 
necessarily 
stop 
at 
a 
node. 


Invalid: 
Invalid 
value. 


Note 


• 
For 
KUKA.AMR 
OS 
V2.3.4 
and 
later. 
• 
The 
KMP 
should 
be 
in 
DebugMode. 
1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
Behavior. 
2. 
Select 
the 
KMP 
and 
set 
it 
to 
DebugMode. 
3. 
Edit 
the 
settings. 
4. 
Click 
the 
Set 
button. 
5. 
Restart 
the 
KMP. 
5.10 
Speed 
and 
tolerance 
The 
user 
can 
modify 
the 
maximum 
speeds 
and 
positioning 
tolerances 
of 
the 
KMP. 
However, 
this 
should 
only 
be 
performed 
when 
necessary 
and 
only 
by 
authorized 
personnel. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
53/190

<!-- export-segment: 54 -->

Configuration 


KUKA.AMR 
Suite 
2.4 


NOTICE
The 
parameters 
set 
here 
are 
the 
maximum 
that 
the 
KMP 
is 
allowed 
to 
reach. 
Hence, 
when 
receiving 
a 
mission 
from 
the 
fleet 
manager, 
the 
KMP 
speed, 
for 
example, 
is 
limited 
to 
the 
lower 
of 
the 
mission-set 
speed 
and 
the 
parameters 
set 
here. 


Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
SpeedAndTolerance. 
Fig. 
5-29: 
Configuration 
of 
speed 
and 
tolerance 


2. 
Edit 
the 
settings. 
3. 
Click 
the 
Set 
button. 
4. 
Restart 
the 
KMP. 
5.11 
QR 
code 
type 
KUKA.AMR 
OS 
supports 
several 
types 
of 
QR 
code 
(see 
table 
below). 
This 
interface 
allows 
the 
user 
to 
specify 
the 
type 
of 
QR 
code 
used, 
if 
any. 


54/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 55 -->

KUKA.AMR 
Suite 
2.4 


QRCodeTypeSamplepictureKUKACodeV2KUKACodeV1SwisslogCodeHikCode
Configuration 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
55/190

<!-- export-segment: 56 -->

Configuration 


KUKA.AMR 
Suite 
2.4 


QR 
Code 
Type 


Sample 
picture 


HAIROU 
Code 


Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
QRCodeType. 
Fig. 
5-30: 
Configuration 
of 
QR 
code 
type 


2. 
Select 
the 
QR 
Code 
Type. 
3. 
Click 
the 
Set 
button. 
5.12 
Checking 
the 
vehicle 
receiver 
FNC 
FNC 
configuration 
allows 
for 
the 
communication 
between 
KUKA.AMR 
OS 
and 
FNC, 
which 
is 
an 
integral 
part 
of 
the 
FNX 
system. 
The 
latter 
is 
only 
available 
on 
select 
models. 
Refer 
to 
the 
hardware 
document 
of 
the 
KMP 
for 
details. 



Users 
do 
not 
need 
to 
modify 
this 
configuration 
as 
it 
is 
pre-configured 
at 
the 
time 
of 
manufacturing. 
However, 
users 
need 
to 
check 
the 
relevant 
parameters 
of 
this 
configuration 
as 
they 
are 
required 
when 
using 
FNB 
(the 
Carry 
Control 
Unit). 


56/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 57 -->

KUKA.AMR 
Suite 
2.4 


NOTICE
FNC 
configuration 
only 
applies 
to 
the 
KMP 
600W-C-U. 


Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
FNC. 
Fig. 
5-31: 
FNC 
configuration 


2. 
Click 
the 
Query 
button 
to 
display 
the 
FNC 
parameters. 
5.13 
Trailer 
model 
configuration 
KUKA.AMR 
OS 
allows 
users 
to 
establish 
models 
for 
different 
trailers. 
This 
is 
used 
for 
trailer 
motion 
planning 
and 
collision 
detection. 



Refer 
to 
the 
KMP 
hardware 
document 
to 
check 
whether 
the 
KMP 
sup


ports 
this 
feature. 


Procedure 


1. 
Login 
as 
advanced 
user 
(>>> 
4.2 
"Switching 
between 
regular 
and 
advanced 
user 
interfaces" 
Page 
14). 
2. 
Navigate 
to 
BaseInfo 
> 
SiteConfiguration 
> 
TrailerModelConfiguration. 
Configuration 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
57/190

<!-- export-segment: 58 -->

KUKA.AMR 
Suite 
2.4 


Configuration 



Fig. 
5-32: 
Trailer 
Model 
configuration 


3. 
Edit 
the 
settings 
according 
to 
the 
picture 
of 
the 
trailer 
model 
on 
the 
right 
side. 
(Or 
click 
the 
Load 
XML 
button 
to 
select 
the 
trailer 
model 
file 
and 
skip 
to 
4) 
4. 
Click 
the 
Save 
XML 
button. 
5. 
Click 
the 
Upload 
XML 
to 
KMP 
button. 
6. 
Restart 
the 
KMP. 
5.14 
Robot 
size 
configuration 
When 
the 
KMP 
is 
equipped 
with 
a 
fixed 
overhanging 
top 
module, 
the 
KMP 
size 
must 
be 
changed 
to 
reflect 
the 
actual 
footprint. 
The 
new 
size 
is 
used 
for 
path 
planning 
and 
other 
algorithms. 



Fig. 
5-33: 
Robot 
size 
configuration 


Configuring 
symmetrical 
upper-mounted 
equipment 


1. 
Login 
as 
advanced 
user 
(>>> 
4.2 
"Switching 
between 
regular 
and 
advanced 
user 
interfaces" 
Page 
14). 
2. 
Select 
the 
KMP. 
3. 
Navigate 
to 
BaseInfo 
> 
FactoryConfiguration 
> 
RobotSize. 
4. 
Select 
Symmetric 
top 
module. 
5. 
Click 
Query 
to 
display 
the 
currently 
used 
parameters. 
6. 
Edit 
the 
Device 
X 
Size 
and 
Device 
Y 
Size 
parameters. 
58/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 59 -->

KUKA.AMR 
Suite 
2.4 


7. 
Click 
Set. 
8. 
Restart 
the 
KMP. 
Configuring 
asymmetrical 
upper-mounted 
equipment 


Configuration 



Fig. 
5-34: 
Robot 
size 
configuration 
-Asymmetric 
top 
module 


1. 
Login 
as 
advanced 
user 
(>>> 
4.2 
"Switching 
between 
regular 
and 
advanced 
user 
interfaces" 
Page 
14). 
2. 
Select 
the 
KMP. 
3. 
Navigate 
to 
BaseInfo 
> 
FactoryConfiguration 
> 
RobotSize. 
4. 
Select 
Asymmetric 
top 
module. 
5. 
Click 
Query 
to 
display 
the 
currently 
used 
parameters. 
6. 
Edit 
the 
Front/Rear/Left/Right 
protrusion 
size. 
These 
parameters 
represent 
the 
dimensions 
of 
how 
far 
the 
upper-
mounted 
equipment 
extends 
beyond 
the 
KMP 
in 
different 
directions. 


7. 
Click 
Set. 
8. 
Restart 
the 
KMP. 
5.15 
KMP+ 
parameter 
configuration 
KMP+ 
refers 
to 
a 
KMP 
platform 
equipped 
with 
an 
active 
device 
(AMR 
Type-B), 
such 
as 
a 
conveyor. 


Procedure 


1. 
Login 
as 
advanced 
user 
(>>> 
4.2 
"Switching 
between 
regular 
and 
advanced 
user 
interfaces" 
Page 
14). 
2. 
Navigate 
to 
BaseInfo 
> 
FactoryConfiguration 
> 
KMPPlus. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
59/190

<!-- export-segment: 60 -->

KUKA.AMR 
Suite 
2.4 


Configuration 



Fig. 
5-35: 
KMP+ 
configuration 


3. 
Click 
Query 
to 
display 
the 
currently 
used 
parameters 
KMP+ 
Device 
Type 
and 
KMP+ 
Controller 
IP 
from 
KMP. 
4. 
Edit 
the 
KMP+ 
Device 
Type 
and 
KMP+ 
Controller 
IP 
and 
Click 
Set. 
5. 
Restart 
the 
KMP. 
60/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 61 -->

KUKA.AMR 
Suite 
2.4 


6 
Basic 
controller 
commands 


6.1 
Jogging 
Description 
KUKA.AMR 
Suite 
can 
be 
used 
to 
jog 
the 
KMP, 
e.g. 
when 
mapping 
the 
environment. 



Fig. 
6-1: 
Interface 
of 
jogging 


No. 
Name 
Description 
Notes 
1 
Left 
Wheel 
Angle 
The 
angle 
of 
the 
left 
wheel 
relative 
to 
the 
KMP 
body’s 
coordinate 
system. 
Unit: 
degrees. 
This 
only 
applies 
to 
KMP 
3000P 
series. 
2 
Right 
Wheel 
Angle 
The 
angle 
of 
the 
right 
wheel 
relative 
to 
the 
KMP 
body’s 
coordinate 
system. 
Unit: 
degrees. 
3 
Enable 
• 
Checked: 
The 
jogging 
feature 
is 
enabled. 
• 
Unchecked: 
The 
jogging 
feature 
is 
disabled. 


Basic 
controller 
commands 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
61/190

<!-- export-segment: 62 -->

KUKA.AMR 
Suite 
2.4 


Basic 
controller 
commands

No. 
Name 
Description 
Notes 
4 
Mode 
• 
Diff: 
This 
mode 
is 
only 
applicable 
to 
KMPs 
with 
a 
differential 
drive 
chassis, 
such 
as 
the 
KMP 
1500P 
series 
and 
KMP 
600P 
series. 
• 
OmniNormal: 
This 
mode 
applies 
to 
KMPs 
with 
an 
omni-directional 
chassis 
using 
two 
differential 
drive 
wheel 
sets, 
such 
as 
the 
KMP 
3000P 
series. 
In 
this 
mode, 
the 
KMP 
can 
be 
controlled 
to 
move 
forward/ 
backward/diagonally 
by 
pressing 
Ctrl 
and 
Up/Down/Left/Right 
arrow 
keys. 
• 
OmniDiff: 
This 
mode 
applies 
to 
KMPs 
with 
an 
omni-directional 
chassis 
using 
two 
differential 
drive 
wheel 
sets, 
such 
as 
the 
KMP 
3000P 
series. 
In 
this 
mode, 
the 
angles 
of 
the 
wheel 
sets 
need 
to 
be 
adjusted 
first 
by 
pressing 
Ctrl 
and 
Left/ 
Right 
arrow 
keys. 
Then 
press 
Ctrl 
and 
Up/Down 
arrow 
keys 
to 
jog 
the 
KMP 
along 
the 
direction 
of 
the 
wheel 
sets. 
5 
Arrow 
Keys 
Status 
Status 
of 
the 
arrow 
keys. 
A 
yellow 
color 
indicates 
that 
the 
corresponding 
arrow 
key 
is 
pressed. 


Precondition 


• 
The 
selected 
KMP 
is 
in 
DebugMode. 
Refer 
to 
(>>> 
4.3 
"KMP 
list" 
Page 
15). 
Procedure 


1. 
Check 
the 
Enable 
checkbox. 
2. 
Select 
the 
jogging 
mode 
according 
to 
the 
KMP. 
3. 
Press 
Ctrl 
and 
Up/Down/Left/Right 
arrow 
keys 
on 
the 
keyboard 
to 
jog 
the 
KMP. 
6.2 
Commonly 
used 
commands 


Description 


KUKA.AMR 
Suite 
provides 
a 
list 
of 
commonly 
used 
commands, 
such 
as 
switching 
between 
modes 
and 
clearing 
errors. 
It 
can 
be 
found 
under 
Controller 
> 
CommonCmd 
tab 
page. 


62/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 63 -->

KUKA.AMR 
Suite 
2.4 


Basiccontrollercommands
Fig. 
6-2: 
Commonly 
used 
commands 


Button 
Description 
When 
to 
use 
Restriction 
Force 
DebugMode 
While 
the 
hardware 
switch 
on 
the 
KMP 
is 
in 
AutoMode, 
click 
this 
button 
to 
switch 
the 
KMP 
to 
Debug-
Mode. 
The 
KMP 
is 
not 
equipped 
with 
a 
debug 
mode 
switch 
state. 
The 
hardware 
switch 
on 
the 
KMP 
must 
be 
in 
AutoMode. 
Restore 
AutoMode 
While 
the 
hardware 
switch 
on 
the 
KMP 
is 
set 
to 
AutoMode, 
click 
this 
button 
to 
switch 
the 
KMP 
back 
to 
AutoMode. 
To 
switch 
the 
KMP 
back 
to 
AutoMode 
if 
it 
has 
been 
forced 
to 
DebugMode. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
63/190

<!-- export-segment: 64 -->

KUKA.AMR 
Suite 
2.4 


Basic 
controller 
commands

Button 
Description 
When 
to 
use 
Restriction 
Clear 
Errors 
Clear 
the 
errors 
reported 
by 
the 
KUKA.AMR 
OS 
control 
module. 
To 
clear 
some 
non-fatal 
errors 
that 
the 
KMP 
cannot 
recover 
from 
automatically. 
The 
KMP 
must 
be 
in 
DebugMode. 
Init 
Hardware 
Perform 
the 
hardware 
initialization, 
i.e.: 
1. 
Clear 
errors. 
2. 
Enable 
motors. 
3. 
Configure 
parameters 
of 
the 
KUKA.AMR 
OS 
control 
module. 
4. 
Calculate 
the 
gyro 
zero 
bias. 
5. 
Calibrate 
the 
lift. 
6. 
Perform 
hardware 
self-test. 
The 
KMP 
automatically 
performs 
the 
hardware 
initialization 
at 
startup. 
If 
this 
process 
fails, 
KUKA.AMR 
OS 
reports 
0xB28 
and 
0x8303 
error 
codes. 
To 
recover 
from 
these 
errors, 
use 
this 
button 
to 
re-initialize. 
Stop 
Stop 
the 
KMP 
movement. 
Lift 
Up 
Raise 
the 
lift. 
Lift 
Down 
Lower 
the 
lift. 



Refer 
to 
(>>> 
4.3 
"KMP 
list" 
Page 
15) 
for 
“Different 
KMP 
States” 
and 
“Switching 
Between 
Operating 
Modes”. 


NOTICE
Some 
fatal 
errors 
cannot 
be 
cleared 
by 
clicking 
the 
Clear 
Errors 
button. 
They 
can 
only 
be 
cleared 
by 
pressing 
the 
hardware 
reset 
button. 
Refer 
to 
(>>> 
11.1.2 
"KUKA.AMR 
OS 
control 
module 
message 
codes" 
Page 
169) 
for 
more 
information. 


6.3 
Turn 
command 
Description 


KUKA.AMR 
Suite 
provides 
an 
interface 
for 
the 
user 
to 
command 
the 
KMP 
to 
perform 
rotations. 
It 
can 
be 
found 
under 
Controller 
> 
TurnCmd. 


64/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 65 -->

KUKA.AMR 
Suite 
2.4 


Basiccontrollercommands
Fig. 
6-3: 
Turn 
command 


Item 
Description 
With 
Tray 
If 
checked, 
the 
tray 
rotates 
with 
the 
KMP. 
Otherwise, 
the 
tray’s 
orientation 
remains 
constant 
relative 
to 
the 
map. 
This 
option 
applies 
only 
to 
KMPs 
with 
lifts 
that 
can 
rotate 
independently 
from 
the 
chassis, 
such 
as 
the 
KMP 
600W-C-U 
diffDrive 
and 
only 
when 
the 
lift 
is 
up. 
Relative 
rotation 
If 
checked, 
the 
KMP 
rotates 
relative 
to 
its 
current 
orientation. 
Otherwise, 
the 
KMP 
rotates 
to 
the 
specified 
angle 
in 
the 
MAP 
coordinate 
system. 
Commanded 
angles 
A 
positive 
value 
indicates 
a 
counterclockwise 
rotation 
while 
a 
negative 
value 
indicates 
a 
clockwise 
rotation, 
unit: 
degrees. 



Relative 
rotation 
is 
not 
supported 
in 
KUKA.AMR 
OS 
V2.2.0 
or 
earlier 
versions. 


NOTICE
The 
actual 
angle 
of 
rotation 
depends 
on 
the 
selected 
angle 
value 
and 
whether 
relative 
or 
absolute 
rotation 
is 
selected. 
For 
example, 
if 
the 
user 
selects 
0 
degrees, 
the 
KMP 
does 
not 
move 
if 
relative 
rotation 
is 
selected. 
If 
absolute 
rotation 
is 
selected, 
the 
KMP 
rotates 
to 
align 
itself 
with 
the 
map’s 
coordinate 
system. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
65/190

<!-- export-segment: 66 -->

Basic 
controller 
commands 


KUKA.AMR 
Suite 
2.4 


Precondition 


• 
The 
KMP 
is 
in 
DebugMode. 
• 
The 
lift 
is 
up, 
if 
applicable. 
Procedure 


1. 
Select 
the 
rotation 
mode 
(with 
or 
without 
tray). 
2. 
Select 
whether 
relative 
rotation 
is 
desired. 
3. 
Select 
the 
rotation 
angle. 
4. 
Click 
the 
Turn 
button. 
6.4 
Controller 
module 
parameters 
Fig. 
6-4: 
Controller 
module 
parameters 
interface 


Querying 
controller 
module 
parameters 


1. 
Navigate 
to 
Controller 
> 
Status 
> 
ControlParams. 
2. 
Select 
the 
KMP. 
3. 
Click 
the 
Read 
ControlParameter 
Configuration 
file 
button 
to 
view 
the 
current 
controller 
module 
parameters 
list 
of 
the 
KMP. 
Modifying 
controller 
module 
parameters 


1. 
Navigate 
to 
Controller 
> 
Status 
> 
ControlParams. 
2. 
Select 
the 
KMP. 
3. 
Switch 
the 
KMP 
to 
Debug 
Mode. 
4. 
Click 
the 
Read 
ControlParameter 
Configuration 
file 
button 
to 
view 
the 
current 
controller 
module 
parameters 
list 
of 
the 
KMP. 
5. 
Click 
the 
Copy 
to 
TheRight 
button 
to 
copy 
the 
control 
parameters 
from 
the 
left 
side 
to 
the 
right 
text 
box. 
6. 
Modify 
the 
parameter 
data 
in 
the 
right 
text 
box, 
then 
click 
the 
Modify 
ControlParameter 
Configuration 
file 
button 
to 
apply 
the 
changes. 
7. 
Click 
the 
Set 
Controller 
Parameters 
button 
to 
make 
the 
change 
take 
effect. 
66/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 67 -->

KUKA.AMR 
Suite 
2.4 


Basiccontrollercommands
Fig. 
6-5: 
Modifying 
controller 
module 
parameters 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
67/190

<!-- export-segment: 68 -->

KUKA.AMR 
Suite 
2.4 


Basic 
controller 
commands 


68/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 69 -->

KUKA.AMR 
Suite 
2.4 


7 
Navigation 
commissioning 


7.1 
Creating 
and 
managing 
maps 
The 
interface 
for 
creating 
and 
managing 
maps 
can 
be 
found 
under 
Navigation 
> 
Mapping 
> 
MapMgrUnit 
> 
Map 
Manager. 


7.1.1 
Viewing 
current 
maps 
Clicking 
the 
Query 
button 
displays 
the 
current 
maps 
available 
on 
the 
KMP. 
The 
“AMR 
SLAMMaps” 
tab 
shows 
the 
SLAM 
maps 
(pgm 
format). 
The 
“AMR 
NavMaps” 
tab 
shows 
all 
the 
navigation 
maps. 
Refer 
to 
(>>> 
7.8 
"Navigation 
map" 
Page 
128). 


Fig.7-1:Viewingcurrentmaps

Inthe“AMRSLAMMaps”tab,themapcurrentlyusedbytheKMPisin-
dicatedwiththeorangecolor.Theselectedmap(leftmouseclick)ishighlightedwithagraycolor.


Fig. 
7-2: 
Currently 
used 
map 
and 
selected 
map 


Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
69/190

<!-- export-segment: 70 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-3: 
AMR 
SLAMMaps 
tab 


7.1.2 
Creating 
a 
SLAM 
map 
KUKA.AMR 
Suite 
is 
used 
to 
map 
the 
environment 
as 
part 
of 
the 
commissioning. 
The 
KMP 
is 
jogged 
to 
cover 
all 
the 
areas 
where 
it 
will 
be 
operating. 


KUKA.AMR 
Suite 
can 
be 
connected 
to 
the 
KMP 
wirelessly 
or 
through 
a 
wired 
connection. 
However, 
a 
wired 
connection 
is 
recommended 
to 
guarantee 
stable 
and 
reliable 
data 
transmission. 


The 
KMP 
can 
be 
jogged 
through 
KUKA.AMR 
Suite 
using 
its 
jogging 
function 
(refer 
to 
(>>> 
6.1 
"Jogging" 
Page 
61)), 
or 
through 
the 
remote 
controller. 


Precondition 


• 
The 
environment 
must 
be 
properly 
prepared 
before 
it 
is 
mapped 
using 
the 
KMP. 
Refer 
to 
(>>> 
7.1.2.1 
"SLAM 
mapping 
best 
practices" 
Page 
74) 
for 
details. 
Procedure 


1. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
MapMgrUnit 
> 
Map 
Create. 
2. 
Click 
the 
Map 
Create 
button. 
Fig. 
7-4: 
Map 
Create 


70/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 71 -->

KUKA.AMR 
Suite 
2.4 


3. 
Enter 
the 
name 
of 
the 
map, 
the 
building 
name 
and 
floor 
number. 
These 
data 
are 
combined 
to 
create 
the 
final 
map 
name. 
The 
user 
can 
rename 
the 
map 
later. 
Refer 
to 
(>>> 
7.1.3 
"Renaming 
a 
map 
in 
the 
KMP" 
Page 
75). 
Fig.7-5:Mapinformation

4.ClickOK.TheKMPisdisplayedasabluerectangle.Thecurrentscandataisdisplayedinred.
Fig. 
7-6: 
Current 
scan 
data 


5. 
Jog 
the 
KMP 
to 
complete 
the 
mapping 
of 
the 
entire 
environment. 
Refer 
to 
(>>> 
7.1.2.1 
"SLAM 
mapping 
best 
practices" 
Page 
74) 
for 
details. 
After 
moving 
about 
ten 
meters, 
the 
mapping 
interface 
will 
display 
the 
map 
that 
is 
being 
constructed 
in 
real 
time. 
If 
the 
KMP 
reads 
a 
QR 
Code 
or 
detects 
a 
reflective 
column 
or 
a 
reflective 
sticker, 
the 
landmark 
information 
is 
recorded 
in 
the 
map. 
The 
recorded 
QR 
Code 
Feature 
is 
displayed 
as 
a 
red 
solid 
square. 
The 
recorded 
reflective 
column 
sticker 
Feature 
is 
displayed 
as 
a 
red 
dot. 
Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
71/190

<!-- export-segment: 72 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-7: 
Complete 
environment 
mapping 


6. 
While 
jogging 
the 
KMP, 
the 
Realtime 
Preview 
button 
can 
be 
clicked 
to 
preview 
the 
map 
globally. 
The 
“Realtime 
Preview” 
button 
is 
displayed 
when 
the 
mapping 
procedure 
is 
started. 
Map 
preview 
and 
rotation 
functions 
are 
available 
in 
KUKA.AMR 
OS 


2.3.3 
or 
later. 
Fig. 
7-8: 
Realtime 
preview 


7. 
After 
mapping 
all 
areas, 
click 
the 
Mapping 
stop 
button. 
The 
map 
is 
constructed. 
Wait 
for 
the 
progress 
bar 
to 
reach 
100%, 
then 
click 
OK. 
Fig. 
7-9: 
Map 
creating 
status 


8. 
Enter 
the 
map 
rotation 
and 
confirmation 
view. 
72/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 73 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-10: 
Map 
rotation 
and 
confirmation 


Item 
Description 
1 
(Optional) 
Click 
to 
rotate 
the 
map 
5 
degrees 
clockwise 
or 
counterclockwise 
2 
Map 
angle 
relative 
to 
the 
initial 
map 
displays 
in 
the 
“Current 
angle” 
text 
field. 
3 
(Optional) 
Enter 
the 
desired 
rotation 
angle 
and 
click 
Rotate 
to 
rotate 
the 
map. 
4 
(Optional) 
Click 
to 
toggle 
grid 
and 
click 
“+” 
or 
“-” 
to 
adjust 
density 
of 
grip. 
5 
Click 
the 
Preview 
button 
to 
view 
the 
edited 
map. 
6 
Click 
the 
Finish 
button 
to 
end 
editing. 


9. 
Click 
Yes 
on 
the 
prompt 
window 
to 
select 
a 
local 
folder 
to 
save 
the 
created 
map. 
Fig. 
7-11: 
Selecting 
a 
local 
folder 
to 
save 
the 
map 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
73/190

<!-- export-segment: 74 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 


10. 
After 
the 
map 
is 
downloaded, 
KUKA.AMR 
Suite 
automatically 
jumps 
to 
the 
map 
editing 
page 
and 
loads 
this 
map. 
To 
edit 
this 
map, 
refer 
to 
(>>> 
7.1.7 
"Cleaning 
and 
editing 
a 
map" 
Page 
79). 
11. 
When 
the 
mapping 
is 
completed, 
the 
newly 
constructed 
map 
can 
be 
viewed 
in 
the 
Map 
Manager 
tab. 
Refer 
to 
(>>> 
7.1.1 
"Viewing 
current 
maps" 
Page 
69). 
7.1.2.1 
SLAM 
mapping 
best 
practices 
Environment 


Before 
mapping 
the 
environment: 


1. 
Remove 
any 
non-permanent 
objects, 
e.g. 
pallets, 
forklifts, 
boxes, 
etc. 
2. 
Ensure 
that 
the 
surfaces 
at 
the 
LiDAR’s 
plane 
are 
not 
shiny. 
3. 
Ensure 
that 
the 
floor 
conditions 
conform 
to 
the 
specification 
in 
the 
KMP’s 
hardware 
documentation. 
4. 
If 
mapping 
long 
hallways 
with 
few 
features, 
add 
boxes 
along 
the 
path. 
They 
can 
be 
removed 
from 
the 
map 
later. 
Mapping 
path 


When 
mapping 
with 
a 
KMP, 
it 
is 
recommended 
to: 


1. 
Return 
to 
the 
starting 
point 
at 
the 
end 
of 
the 
operation, 
then 
overshoot 
by 
ten 
meters, 
if 
possible. 
2. 
Avoid 
long 
lines. 
It 
is 
recommended 
to 
perform 
a 
loop 
every 
100 
meters. 
3. 
A 
circular 
or 
rectangular 
path 
is 
recommended. 
If 
the 
trajectory 
must 
be 
linear, 
it 
is 
recommended 
that 
the 
return 
path 
be 
at 
least 
two 
meters 
away 
from 
the 
initial 
path. 
4. 
Perform 
a 
full 
rotation 
at 
the 
corners. 
5. 
Perform 
a 
full 
rotation 
at 
the 
workstations. 
Example 
paths 



Fig. 
7-12: 
Example 
path 
1 


74/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 75 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-13: 
Example 
path 
2 



Fig. 
7-14: 
Example 
path 
3 



Fig. 
7-15: 
Example 
path 
4 


7.1.3 
Renaming 
a 
map 
in 
the 
KMP 
Procedure 
1. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
MapMgrUnit 
> 
Map 
Manager. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
75/190

<!-- export-segment: 76 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



2. 
Select 
the 
KMP. 
3. 
Click 
the 
Query 
button. 
4. 
Navigate 
to 
the 
AMR 
SLAMMaps 
tab, 
and 
select 
the 
map 
to 
be 
renamed. 
5. 
Click 
the 
Rename 
button. 
Enter 
the 
name 
of 
the 
map, 
the 
building 
name 
and 
floor 
number. 
Click 
OK. 
The 
activated 
map 
is 
not 
allowed 
to 
be 
renamed. 


The 
new 
name 
is 
not 
allowed 
to 
be 
the 
same 
as 
an 
existing 
map. 



Fig. 
7-16: 
Entering 
the 
new 
map 
information 


6. 
Click 
the 
Query 
button 
again 
to 
confirm. 
Fig. 
7-17: 
Rename 
map 
confirmation 


7.1.4 
Deleting 
a 
map 
from 
the 
KMP 
Procedure 


1. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
MapMgrUnit 
> 
Map 
Manager. 
2. 
Select 
the 
KMP. 
3. 
Click 
the 
Query 
button. 
4. 
Navigate 
to 
the 
AMR 
SLAMMaps 
tab 
and 
right-click 
on 
the 
map 
to 
be 
deleted 
and 
select 
Delete 
in 
the 
context 
menu. 
5. 
Click 
the 
Query 
button 
again 
to 
confirm. 
76/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 77 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-18: 
Deleting 
a 
map 
from 
KMP 


7.1.5 
Downloading 
maps 
to 
the 
PC 
Procedure 


1. 
Navigate 
to 
the 
AMR 
SLAMMaps 
tab. 
2. 
Click 
Query 
to 
display 
the 
maps 
available 
in 
the 
KMP. 
3. 
Select 
the 
desired 
map 
and 
click 
Download 
to 
PC. 
4. 
Choose 
the 
local 
path. 
Fig. 
7-19: 
Selecting 
the 
local 
path 


5. 
Wait 
for 
the 
download 
to 
complete. 
Fig. 
7-20: 
Map 
downloading 
status 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
77/190

<!-- export-segment: 78 -->

Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 


Map 
file 
contents 


The 
map 
information 
is 
in 
the 
form 
of 
a 
zip 
file 
containing 
five 
files: 
bin, 
xml, 
yaml, 
pgm, 
and 
png. 



Fig. 
7-21: 
Map 
files 


File 
extension 
File 
description 
Notes 
bin 
The 
original 
mapping 
raw 
data. 
When 
extending 
the 
map, 
the 
KMP 
can 
use 
the 
bin 
file 
as 
the 
old 
map 
to 
guarantee 
a 
higher 
precision. 
pgm 
The 
map 
that 
can 
be 
directly 
loaded 
and 
used 
by 
the 
KMP. 
yaml 
Map 
information. 
xml 
Feature 
information 
such 
as 
QR 
codes, 
reflective 
columns, 
and 
reflective 
stickers. 
png 
Picture 
file 
generated 
from 
the 
pgm 
file. 
It 
is 
used 
to 
display 
the 
map 
on 
KUKA.AMR 
Fleet. 


7.1.6 
Opening 
a 
Map 
in 
KUKA.AMR 
Suite 
Precondition 


1. 
The 
xml, 
yaml 
and 
pgm 
files 
are 
required. 
2. 
The 
bin 
and 
png 
files 
are 
optional. 
3. 
The 
files 
must 
be 
compressed 
in 
a 
zip 
file 
with 
the 
same 
name 
as 
the 
files 
themselves. 
For 
example, 
map 
files 
TestMap_B1_floor_1 
must 
be 
compressed 
in 
a 
zip 
file 
named 
TestMap_B1_floor_1.zip. 
Fig. 
7-22: 
Zip 
file 
name 
example 


Procedure 


1. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
MapMgrUnit 
> 
Map 
Manager. 
2. 
Click 
the 
Open 
button. 
3. 
Browse 
to 
and 
select 
the 
desired 
map 
file. 
78/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 79 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-23: 
Selecting 
the 
desired 
map 
file 


4. 
The 
map 
is 
loaded 
to 
KUKA.AMR 
Suite. 
QR 
codes, 
if 
any, 
are 
displayed 
as 
solid 
red 
squares. 
Reflective 
stickers 
or 
columns 
are 
displayed 
as 
red 
dots. 
Information 
about 
a 
landmark 
can 
be 
displayed 
by 
selecting 
it 
in 
the 
map 
(left 
mouse 
click). 
The 
information 
is 
displayed 
in 
the 
SelectedFeatures 
tab. 
Fig. 
7-24: 
Loaded 
map 
with 
features 


7.1.7 
Cleaning 
and 
editing 
a 
map 
Before 
using 
the 
map 
for 
navigation, 
it 
is 
recommended 
to 
remove 
noise 
and 
non-permanent 
features, 
e.g. 
user 
leg 
scans, 
pallets, 
etc. 


Map 
editing 
in 
GIMP 


1. 
Download 
and 
install 
the 
latest 
version 
of 
GIMP. 
Fig. 
7-25: 
GIMP 


2. 
Open 
a 
local 
map 
(pgm) 
using 
GIMP. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
79/190

<!-- export-segment: 80 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-26: 
Opening 
a 
local 
map 


3. 
Remove 
noise 
and 
repair 
walls 
and 
contours. 
Black 
pixels 
represent 
fixed 
objects 
such 
as 
walls, 
gray 
represents 
areas 
not 
scanned 
by 
lasers, 
and 
white 
areas 
represent 
free 
areas 
without 
obstacles. 
When 
adjusting 
black 
pixels, 
e.g. 
walls, 
it 
is 
recommended 
to 
use 
a 
tool 
with 
a 
one-pixel 
size. 
4. 
Export 
the 
modified 
map 
as 
pgm 
file, 
preferably 
under 
the 
original 
name. 
5. 
Recompress 
the 
map 
files, 
bin, 
yaml, 
xml, 
png 
and 
the 
cleaned 
pgm, 
under 
the 
same 
name. 
6. 
Load 
the 
map 
to 
the 
KMP. 
Refer 
to 
(>>> 
7.1.8 
"Uploading 
a 
map 
to 
the 
KMP" 
Page 
82). 
When 
extending 
the 
map, 
it 
should 
be 
considered 
that 
there 
may 
be 
inconsistencies 
between 
the 
cleaned 
pgm 
and 
raw 
bin 
files. 


Map 
editing 
in 
KUKA.AMR 
Suite 


While 
it 
is 
recommended 
to 
use 
GIMP 
to 
edit 
a 
map, 
KUKA.AMR 
Suite 
can 
also 
be 
used 
to 
edit 
small-size 
maps 
(100 
m2 
or 
smaller). 



Fig. 
7-27: 
Toolbox 
in 
Map 
Manager 


80/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 81 -->

KUKA.AMR 
Suite 
2.4 


Tool 
Description 
Notes 
Pen 
tool, 
used 
for 
free 
drawing. 
• 
With 
a 
white 
contour 
color 
and 
an 
appropriate 
thickness, 
the 
Pen 
tool 
can 
be 
used 
to 
erase 
noises. 
• 
With 
a 
black 
contour 
color 
and 
a 
1-pixel 
thickness, 
the 
Pen 
tool 
can 
be 
used 
to 
repair 
walls. 
Select 
an 
object. 
Add 
text. 
Not 
supported 
by 
KUKA.AMR 
OS 
Draw 
a 
circle. 
• 
With 
a 
white 
contour 
color 
and 
a 
white 
fill 
color, 
it 
can 
be 
used 
to 
erase 
noises. 
Draw 
a 
rectangle. 
• 
With 
a 
white 
contour 
color 
and 
a 
white 
fill 
color, 
it 
can 
be 
used 
to 
erase 
noises. 
Draw 
an 
arrow. 
Not 
supported 
by 
KUKA.AMR 
OS 
Draw 
a 
line. 
• 
With 
a 
black 
contour 
color 
and 
a 
1-pixel 
thickness, 
it 
can 
be 
used 
to 
repair 
walls. 
Send 
to 
back. 
Bring 
to 
front. 
Set 
contour 
color 
and 
thickness. 


Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
81/190

<!-- export-segment: 82 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 


Tool 
Description 
Notes 
Set 
fill 
color. 


1. 
Open 
the 
desired 
map 
in 
KUKA.AMR 
Suite. 
Refer 
to 
(>>> 
7.1.6 
"Opening 
a 
Map 
in 
KUKA.AMR 
Suite" 
Page 
78). 
2. 
Click 
the 
Enable 
Edit 
button. 
3. 
Use 
the 
tool 
box 
on 
the 
left 
to 
edit 
the 
map. 
4. 
Click 
Save. 
5. 
Click 
the 
Disable 
Edit 
button 
to 
exit 
the 
editing 
mode. 
7.1.8 
Uploading 
a 
map 
to 
the 
KMP 
KUKA.AMR 
Suite 
can 
be 
used 
to 
upload 
a 
map 
to 
the 
KMP, 
e.g. 
after 
cleaning 
it 
and 
editing 
it 
by 
GIMP. 


Procedure 


1. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
MapMgrUnit 
> 
Map 
Manager. 
2. 
Open 
the 
desired 
Map 
in 
KUKA.AMR 
Suite. 
Refer 
to 
(>>> 
7.1.6 
"Opening 
a 
Map 
in 
KUKA.AMR 
Suite" 
Page 
78). 
3. 
Click 
the 
Upload 
to 
AMR 
button. 
4. 
Wait 
for 
the 
uploading 
to 
complete. 
Fig. 
7-28: 
Upload 
confirmation 


82/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 83 -->

KUKA.AMR 
Suite 
2.4 


7.1.9 
Activating 
a 
map 
on 
the 
KMP 
KUKA.AMR 
Suite 
can 
be 
used 
to 
activate 
a 
map 
on 
the 
KMP. 
The 
activated 
map 
can 
be 
used 
for 
the 
KMP 
navigation. 


Procedure 


1. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
MapMgrUnit 
> 
Map 
Manager. 
2. 
Click 
the 
Query 
button. 
3. 
Select 
(left 
mouse 
click) 
the 
desired 
map. 
4. 
Click 
the 
Switch 
button. 
Wait 
for 
the 
process 
to 
be 
completed. 
Fig. 
7-29: 
Map 
activation 
status 


7.1.10 
Deploying 
a 
map 
to 
multiple 
KMPs 
Since 
the 
LiDARs 
on 
the 
KMPs 
are 
calibrated, 
it 
is 
not 
necessary 
to 
map 
the 
same 
environment 
with 
each 
KMP 
in 
the 
application, 
even 
if 
they 
are 
of 
different 
types. 
Instead, 
the 
environment 
can 
be 
mapped 
with 
a 
single 
KMP 
and 
the 
resulted 
map 
is 
deployed 
to 
the 
remaining 
KMPs. 


Procedure 


1. 
Connect 
to 
the 
desired 
KMP. 
2. 
Load 
the 
desired 
map 
to 
the 
KMP. 
Refer 
to 
(>>> 
7.1.8 
"Uploading 
a 
map 
to 
the 
KMP" 
Page 
82). 
3. 
Repeat 
for 
the 
remaining 
KMPs. 
The 
map 
on 
the 
KMP 
should 
be 
activated 
if 
it 
is 
intended 
for 
navigation. 


7.1.11 
Uploading 
a 
map 
to 
KUKA.AMR 
Fleet 
KUKA.AMR 
Fleet 
requires 
the 
map 
information 
for 
creating 
navigation 
graphs. 
KUKA.AMR 
Suite 
can 
be 
used 
to 
upload 
a 
map 
from 
the 
KMP 
directly 
to 
KUKA.AMR 
Fleet. 


Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
83/190

<!-- export-segment: 84 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 


Precondition 


• 
The 
IP 
address 
of 
KUKA.AMR 
Fleet 
is 
configured 
on 
the 
KMP. 
Procedure 


1. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
MapMgrUnit 
> 
Map 
Manager. 
2. 
Select 
the 
map 
to 
be 
uploaded 
to 
KUKA.AMR 
Fleet. 
3. 
Click 
the 
Upload 
to 
Fleet 
button. 
Fig.7-30:Uploadingconfirmation

4.EnterKUKA.AMRFleetusernameandpassword.
Fig. 
7-31: 
Entering 
KUKA.AMR 
Fleet 
username 
and 
password 


7.1.12 
Extending 
a 
SLAM 
map 
The 
map 
extension 
feature 
allows 
the 
user 
to 
extend 
a 
previously 
mapped 
area. 
This 
is 
useful 
when 
an 
application 
is 
implemented 
in 
stages 
where 
the 
area 
covered 
by 
the 
KMPs 
grows 
over 
time. 


Procedure 


1. 
Connect 
KUKA.AMR 
Suite 
and 
KMP 
using 
wired 
or 
wireless 
connection. 
The 
former 
is 
preferred 
for 
a 
stable 
and 
reliable 
data 
transmission. 
2. 
Jog 
the 
KMP 
to 
a 
location 
in 
the 
original 
map 
with 
rich 
and 
unchanged 
features. 
It 
should 
also 
be 
close 
to 
the 
new 
area. 
3. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
MapMgrUnit 
> 
Map 
Extend. 
84/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 85 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-32: 
Map 
Create 


4. 
Click 
the 
Map 
Extend 
button. 
5. 
Select 
the 
map 
to 
be 
extended. 
6. 
Select 
the 
data 
type 
for 
map 
extension 
(Raw 
or 
pgm 
format). 
Refer 
to 
(>>> 
7.1.5 
"Downloading 
maps 
to 
the 
PC" 
Page 
77) 
for 
differences. 
7. 
Type 
the 
name 
of 
the 
extended 
map. 
8. 
Select 
the 
initialization 
method 
(Manual 
or 
QRCode). 
• 
If 
Manual 
mode 
is 
selected, 
click 
Map 
Refresh. 
Manually 
drag 
the 
KMP 
and 
adjust 
its 
position 
to 
match 
the 
point 
cloud 
on 
the 
map. 
Then 
click 
Location 
Initialize. 
When 
the 
quality 
displays 
RELIABLE, 
click 
OK. 
Refer 
to 
(>>> 
7.2 
"Localizing 
the 
KMP 
on 
a 
SLAM 
map" 
Page 
88). 
• 
If 
QRCode 
is 
selected, 
jog 
the 
KMP 
to 
a 
QR 
code 
that 
has 
been 
mapped. 
When 
the 
code 
info 
is 
displayed, 
click 
OK. 
Fig. 
7-33: 
Map 
Extend 
information 


9. 
Wait 
for 
the 
progress 
bar 
in 
the 
pop-up 
window 
to 
reach 
100%. 
The 
KMP 
is 
then 
displayed 
in 
the 
extended 
map. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
85/190

<!-- export-segment: 86 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 


10. 
Jog 
the 
KMP 
around 
the 
area 
to 
be 
extended 
and 
then 
back 
to 
the 
starting 
point 
to 
form 
a 
loop. 
Refer 
to 
(>>> 
7.1.2.1 
"SLAM 
mapping 
best 
practices" 
Page 
74). 
11. 
During 
the 
mapping 
process, 
the 
Realtime 
Preview 
button 
can 
be 
clicked 
to 
preview 
the 
map 
globally. 
The 
“Realtime 
Preview” 
button 
is 
displayed 
when 
the 
mapping 
procedure 
is 
started. 
Fig. 
7-34: 
Realtime 
preview 


12. 
Click 
Mapping 
Stop. 
13. 
The 
extended 
map 
information 
is 
displayed. 
Of 
particular 
interest 
is 
the 
offset. 
Refer 
to 
(>>> 
7.1.12.2 
"Extended 
map 
offset" 
Page 
86). 
7.1.12.1 
Using 
raw 
map 
data 
vs. 
PGM 
image 
file 
If 
the 
map 
has 
not 
undergone 
any 
modifications, 
the 
Raw 
Map 
Data 
is 
preferred 
as 
it 
can 
provide 
an 
extended 
map 
with 
higher 
quality. 
However, 
if 
the 
map 
has 
been 
edited, 
especially 
with 
operations 
such 
as 
rotation 
and 
stitching, 
then 
the 
PGM 
Image 
File 
should 
be 
selected 
instead. 


7.1.12.2 
Extended 
map 
offset 
The 
extended 
map 
offset 
refers 
to 
the 
change 
in 
the 
origin 
of 
the 
extended 
map 
relative 
to 
the 
original 
map. 
If 
there 
is 
already 
a 
graph 
created 
in 
KUKA.AMR 
Fleet 
Manager 
based 
on 
the 
original 
map, 
the 
offset 
information 
can 
be 
used 
to 
adjust 
the 
graph 
in 
KUKA.AMR 
Fleet 
(refer 
to 
the 
KUKA.AMR 
Fleet 
document 
for 
more 
information). 



Fig. 
7-35: 
Offset 
information 


If 
the 
pop-up 
window 
is 
closed 
without 
taking 
note 
of 
the 
offset, 
the 
information 
can 
be 
found 
in 
the 
yaml 
file. 


86/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 87 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-36: 
Offset 
information 
in 
the 
yaml 
file 


7.1.13 
Batch 
map 
uploading 
and 
activation 
KUKA.AMR 
Suite 
allows 
the 
user 
to 
batch-upload 
maps 
to 
connected 
KMPs. 


Procedure 



Fig. 
7-37: 
Batch 
operation 
-Upload/Switch 


1. 
Open 
the 
map. 
2. 
Click 
Batch 
operation, 
upload 
or 
switch. 
3. 
Click 
Load 
AMRs 
in 
the 
network 
and 
wait 
for 
the 
KMP 
list 
to 
be 
loaded. 
4. 
Select 
the 
KMPs. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
87/190

<!-- export-segment: 88 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-38: 
Selecting 
the 
KMPs 
to 
be 
uploaded 


5. 
Click 
OK 
and 
wait 
for 
the 
batch 
operation 
to 
complete. 
Fig. 
7-39: 
Batch 
uploading 
completed 


7.2 
Localizing 
the 
KMP 
on 
a 
SLAM 
map 


The 
purpose 
of 
localizing 
the 
KMP 
on 
a 
map 
is 
to 
“teach” 
the 
KMP 
its 
initial 
location 
in 
the 
map. 
This 
is 
necessary 
when 
the 
KMP 
reports 
an 
"unreliable 
positioning" 
error 
after 
booting 
up 
or 
switching 
maps. 


Procedure 


1. 
Switch 
the 
KMP 
the 
correct 
map, 
if 
applicable. 
2. 
Navigate 
to 
Navigation 
> 
Location 
> 
initLocation. 
88/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 89 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
7-40: 
Interface 
of 
InitLocation 


3. 
Click 
Map 
Refresh. 
The 
cloud 
data, 
as 
seen 
by 
the 
KMP, 
is 
displayed. 
Below 
the 
Map 
Refresh 
button, 
some 
information 
about 
the 
current 
KMP 
is 
displayed: 



Fig. 
7-41: 
Displayed 
KMP 
information 


• 
mapName: 
the 
name 
and 
path 
of 
the 
current 
map 
• 
pose: 
the 
position 
of 
the 
KMP 
in 
the 
map 
• 
quality: 
whether 
the 
positioning 
is 
reliable 
• 
pointnumber: 
the 
number 
of 
valid 
points 
in 
the 
laser 
point 
cloud 
• 
error_info: 
error 
message 
4. 
Left-click 
in 
the 
map 
where 
the 
KMP 
is 
actually 
located. 
A 
small 
triangle, 
representing 
the 
KMP, 
and 
black 
point 
clouds 
are 
displayed. 
Fig. 
7-42: 
Displayed 
KMP 
and 
point 
clouds 


5. 
Click 
and 
rotate 
the 
triangle 
to 
align 
the 
black 
cloud 
data 
with 
the 
map 
contour. 
For 
small 
adjustments, 
the 
fine-tuning 
buttons 
in 
the 
upper 
right 
corner 
can 
be 
used. 
Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
89/190

<!-- export-segment: 90 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-43: 
Aligning 
the 
black 
cloud 
data 
with 
the 
map 
contour 



Fig. 
7-44: 
Fine-tuning 
buttons 


6. 
Click 
Location 
initial. 
The 
red 
point 
cloud 
data 
now 
also 
match 
the 
map 
contour, 
indicating 
that 
the 
localization 
initialization 
is 
complete. 
90/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 91 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-45: 
Complete 
localization 
initialization 


7. 
Click 
Map 
Refresh. 
Fig. 
7-46: 
Refreshed 
map 


Feature 
extension 


The 
feature 
extension 
function 
of 
KUKA.AMR 
Suite 
can 
be 
used 
to 
add 
landmarks 
to 
the 
map 
to 
assist 
with 
localization, 
especially 
in 
highly 
dynamic 
environments. 


Procedure 


1. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
MapMgrUnit 
> 
Feature 
Extend. 
2. 
Click 
the 
Feature 
Extend 
button. 
3. 
Select 
the 
map. 
4. 
Select 
the 
map 
type 
(Raw 
Map 
Data 
or 
PGM) 
5. 
Select 
the 
feature 
type 
(QR, 
REFLECTIVE 
POST 
or 
REFLECTIVE). 
6. 
Select 
the 
initialization 
method, 
Manual 
or 
QRCode. 
• 
If 
Manual 
initialization 
is 
selected, 
click 
Map 
Refresh, 
manually 
drag 
the 
KMP 
icon 
and 
adjust 
its 
position 
to 
match 
the 
point 
cloud 
on 
the 
map. 
Then 
click 
Location 
Initialize. 
When 
the 
quality 
displays 
RELIABLE, 
click 
OK. 
• 
If 
the 
QRCode 
initialization 
is 
selected, 
jog 
the 
KMP 
to 
a 
QR 
code 
that 
has 
been 
mapped. 
When 
the 
code 
information 
is 
displayed, 
click 
OK. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
91/190

<!-- export-segment: 92 -->

Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 


7. 
Wait 
for 
the 
progress 
in 
the 
pop-up 
window 
to 
reach 
100%. 
Then, 
the 
KMP 
is 
displayed 
in 
the 
extended 
map. 
Fig. 
7-47: 
Map 
Extend 
information 


8. 
Move 
the 
KMP 
around 
the 
landmarks 
to 
be 
recorded. 
Red 
squares 
for 
QR 
codes 
and 
red 
circles 
for 
reflective 
columns 
will 
be 
displayed 
in 
the 
map 
as 
they 
are 
discovered. 
9. 
During 
the 
mapping 
process, 
the 
Realtime 
Preview 
button 
can 
be 
clicked 
to 
preview 
the 
map 
globally. 
Map 
preview 
and 
rotation 
functions 
are 
available 
in 
KUKA.AMR 
OS 


2.3.3 
or 
later. 
Fig. 
7-48: 
Realtime 
preview 


10. 
After 
all 
the 
landmarks 
are 
recorded, 
jog 
the 
KMP 
back 
to 
the 
starting 
point 
to 
form 
a 
loop. 
11. 
Click 
Mapping 
Stop. 
92/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 93 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-49: 
Map 
creating 
status 


Creating 
or 
updating 
ground 
texture 
maps 


Description 


KMPs 
can 
capture 
ground 
textures 
in 
two 
different 
modes: 


• 
SLAM 
Texture 
Mapping 
Mode: 
Used 
for 
Lidar 
SLAM 
navigation, 
the 
ground 
textures 
are 
recorded 
as 
landmarks. 
(>>> 
7.4.1 
"Creating 
or 
updating 
ground 
texture 
features 
in 
SLAM 
Texture 
Mapping 
Mode" 
Page 
94) 
• 
Color 
Strip 
Texture 
Mapping 
Mode: 
Used 
for 
ground 
texture 
navigation. 
(>>> 
7.4.2 
"Creating 
or 
updating 
ground 
texture 
maps 
in 
Color 
Strip 
Texture 
Mapping 
Mode" 
Page 
99) 
The 
linked 
maps 
(navigation 
map 
and 
business 
map, 
refer 
to 
(>>> 
9 
"Business 
and 
navigation 
maps 
management" 
Page 
139)) 
are 
needed 
for 
creating 
or 
updating 
ground 
texture 
maps. 



Fig. 
7-50: 
Ground 
texture 
mapping 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
93/190

<!-- export-segment: 94 -->

Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 



• 
If, 
after 
clicking 
the 
Start 
button, 
the 
KMP 
does 
not 
move 
or 
stops 
on 
the 
edge, 
check 
the 
errors 
shown 
in 
the 
Controller 
page. 
• 
To 
recover 
from 
errors 
while 
mapping, 
click 
the 
Pause 
button, 
try 
to 
clear 
the 
errors 
and 
then 
click 
the 
Resume 
button. 
• 
To 
exit 
the 
mapping 
procedure: 
‒Click 
the 
Cancel 
button. 
‒Select 
Normal 
Navi 
Mode 
and 
click 
the 
Switch 
Mode 
button. 



Fig. 
7-51: 
Normal 
Navi 
Mode 
-Switch 
Mode 


7.4.1 
Creating 
or 
updating 
ground 
texture 
features 
in 
SLAM 
Texture 
Mapping 
Mode 
Precondition 


• 
Lidar 
SLAM 
mapping 
is 
completed. 
• 
Business 
and 
navigation 
map 
are 
bound, 
and 
the 
linked 
maps 
are 
stored 
in 
the 
local 
PC. 
• 
KMP 
is 
in 
Debug 
Mode. 
Procedure 


1. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
TextureMap. 
2. 
Select 
the 
KMP. 
3. 
Click 
the 
Open 
button 
to 
open 
the 
linked 
maps. 
4. 
Open 
the 
Create 
tab. 
5. 
Select 
SLAM 
Texture 
Mapping 
Mode 
and 
click 
the 
Switch 
Mode 
button. 
The 
business 
map 
in 
the 
linked 
maps 
is 
renamed 
and 
uploaded 
to 
the 
KMP. 
94/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 95 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
7-52: 
Switch 
Mode 
button 



Fig. 
7-53: 
Renaming 
the 
business 
map 



Fig. 
7-54: 
Uploading 
the 
business 
map 


6. 
Navigate 
to 
Navigation 
> 
Location 
> 
Localization 
and 
complete 
the 
initialization 
procedure. 
Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
95/190

<!-- export-segment: 96 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-55: 
Initialization 
procedure 
completion 


7. 
Navigate 
back 
to 
Navigation 
> 
Mapping 
> 
TextureMap. 
The 
KMP 
is 
shown 
on 
the 
map. 
Fig. 
7-56: 
Displaying 
the 
KMP 
on 
the 
map 


8. 
Select 
edges 
to 
capture 
ground 
textures 
along 
these 
edges. 
To 
select 
edges, 
hover 
over 
the 
label 
named 
?How 
to 
select 
edges 
to 
display 
the 
tooltip. 



Fig. 
7-57: 
How 
to 
select 
edges 


9. 
Click 
the 
Test 
to 
Travel 
all 
Selected 
Edges 
button 
to 
simulate 
the 
path 
planning 
result. 
96/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 97 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-58: 
Test 
to 
Travel 
all 
Selected 
Edges 



Fig. 
7-59: 
Uploading 
the 
selected 
Edges 
to 
AMR 


If 
the 
bounding 
rectangle 
of 
all 
the 
selected 
edges 
overlaps 
with 
an 
existing 
Texture 
Area, 
this 
existing 
Texture 
Area 
is 
updated. 



Fig. 
7-60: 
Updating 
the 
existing 
texture 
area 


If 
the 
bounding 
rectangle 
of 
all 
the 
selected 
edges 
overlaps 
with 
no 
existing 
Texture 
Areas, 
a 
new 
Texture 
Area 
is 
created. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
97/190

<!-- export-segment: 98 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-61: 
Creating 
a 
new 
Texture 
Area 


10. 
Observe 
and 
check 
whether 
the 
path 
planning 
result 
is 
correct. 
If 
yes, 
click 
Yes 
to 
continue. 
If 
not, 
click 
No 
and 
go 
back 
to 
step 
8. 
Fig. 
7-62: 
Checking 
the 
path 
planning 
result 


11. 
Click 
the 
Start 
button, 
the 
KMP 
will 
traverse 
the 
selected 
edges 
similar 
to 
the 
simulation 
above 
to 
capture 
ground 
textures. 
12. 
Wait 
for 
the 
KMP 
to 
finish 
the 
traversal. 
Then, 
click 
the 
Stop 
button. 
13. 
Download 
the 
updated 
navigation 
map 
to 
the 
PC. 
(i.e. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
Map 
Management 
> 
Map 
Manager 
tab 
page. 
Click 
Query, 
find 
the 
map, 
right-click 
on 
the 
map 
and 
select 
Download 
to 
PC.) 
14. 
To 
continue 
creating 
or 
updating 
ground 
texture 
features 
after 
completing 
the 
procedure, 
the 
updated 
navigation 
map 
and 
the 
business 
map 
must 
be 
re-linked 
again, 
then 
continue 
with 
step 
3. 
15. 
Select 
Normal 
Navi 
Mode 
and 
click 
the 
Switch 
Mode 
button 
to 
end 
the 
mapping 
procedure. 
98/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 99 -->

KUKA.AMR 
Suite 
2.4 


7.4.2 
Creating 
or 
updating 
ground 
texture 
maps 
in 
Color 
Strip 
Texture 
Mapping 
Mode 
Precondition 


• 
The 
color 
strips 
and 
QR 
codes 
are 
deployed 
properly 
(refer 
to 
the 
related 
document). 
• 
The 
navigation 
map 
is 
stored 
on 
the 
local 
PC. 
‒If 
a 
ground 
texture 
map 
of 
the 
environment 
exits, 
it 
must 
be 
downloaded 
to 
the 
local 
PC 
and 
bound 
to 
a 
business 
map 
before 
it 
is 
updated. 


‒To 
create 
a 
new 
ground 
texture 
map 
of 
the 
environment, 
the 
navigation 
map 
is 
not 
needed. 


• 
Completed 
binding 
of 
a 
business 
map 
to 
the 
navigation 
map 
(if 
any). 
The 
linked 
maps 
are 
stored 
in 
the 
local 
PC. 
• 
KMP 
is 
in 
Debug 
Mode. 
• 
KUKA.AMR 
OS 
V2.4.0 
or 
later. 
• 
Nodes 
with 
negative 
coordinates 
are 
not 
allowed. 
Procedure 


1. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
Texture 
Map. 
2. 
Select 
the 
KMP. 
3. 
Click 
the 
Open 
button 
to 
open 
the 
linked 
maps. 
4. 
Open 
the 
Create 
tab. 
5. 
Select 
Color 
Strip 
Texture 
Mapping 
Mode 
and 
click 
the 
Switch 
Mode 
button. 
The 
business 
map 
in 
the 
linked 
maps 
is 
renamed 
and 
uploaded 
to 
the 
KMP. 
Fig.7-63:SwitchModebutton


Fig.7-64:Renamingthebusinessmap


Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
99/190

<!-- export-segment: 100 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-65: 
Uploading 
the 
business 
map 


6. 
Follow 
the 
tooltips 
in 
the 
Localization 
part 
to 
initialize 
the 
location 
of 
the 
KMP. 
There 
are 
two 
methods: 
• 
QR 
Code: 
Move 
the 
KMP 
onto 
a 
QR 
code 
and 
click 
the 
Initialize 
button. 
• 
Crossing 
Marker: 
Move 
the 
KMP 
onto 
a 
crossing 
marker, 
input 
the 
pose 
of 
the 
KMP, 
and 
click 
the 
Initialize 
button. 
Fig. 
7-66: 
Initialize 
with 
QR 
Code 


100/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 101 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-67: 
Initialize 
with 
Crossing 
Marker 


7. 
Select 
some 
edges 
to 
capture 
ground 
textures 
along 
these 
edges. 
To 
select 
edges, 
hover 
over 
the 
label 
named 
?How 
to 
select 
edges 
to 
display 
the 
tooltip. 



Fig. 
7-68: 
How 
to 
select 
edges 


8. 
Click 
the 
Test 
to 
Travel 
all 
Selected 
Edges 
button 
to 
simulate 
the 
path 
planning 
result. 
Fig. 
7-69: 
Test 
to 
Travel 
all 
Selected 
Edges 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
101/190

<!-- export-segment: 102 -->

KUKA.AMR 
Suite 
2.4 



If 
the 
bounding 
rectangle 
of 
all 
the 
selected 
edges 
overlaps 
with 
an 
existing 
Texture 
Area, 
this 
existing 
Texture 
Area 
is 
updated.

Navigation 
commissioning 



Fig. 
7-70: 
Texture 
Area 
updated 


If 
the 
bounding 
rectangle 
of 
all 
the 
selected 
edges 
overlaps 
with 
no 
existing 
Texture 
Areas, 
a 
new 
Texture 
Area 
is 
created. 



Fig. 
7-71: 
Texture 
Area 
created 


9. 
Observe 
and 
check 
whether 
the 
path 
planning 
result 
is 
correct. 
If 
yes, 
click 
Yes 
to 
continue. 
If 
not, 
click 
No 
and 
go 
back 
to 
step 
7. 
102/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 103 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-72: 
Checking 
the 
path 
planning 
result 


10. 
Click 
the 
Start 
button, 
the 
KMP 
will 
traverse 
the 
selected 
edges 
similar 
the 
simulation 
above 
to 
capture 
ground 
textures. 
11. 
Wait 
for 
the 
KMP 
to 
finish 
the 
traversal. 
Then, 
click 
the 
Stop 
button 
to 
complete 
the 
mapping. 
12. 
Download 
the 
updated 
navigation 
map 
to 
the 
PC. 
(i.e. 
Navigate 
to 
Navigation 
> 
Mapping 
> 
Map 
Management 
> 
Map 
Manager 
tab 
page. 
Click 
Query, 
find 
the 
maps 
in 
the 
KMP 
NavMaps 
tab 
page, 
right-click 
on 
the 
map 
and 
select 
Download 
to 
PC.) 
Fig. 
7-73: 
Selecting 
Download 
to 
PC 


13. 
To 
continue 
creating 
or 
updating 
ground 
texture 
features 
after 
completing 
the 
procedure, 
the 
updated 
navigation 
map 
and 
the 
business 
map 
must 
be 
re-linked 
again, 
then 
continue 
with 
step 
3. 
14. 
Select 
Normal 
Navi 
Mode 
and 
click 
the 
Switch 
Mode 
button 
to 
complete 
the 
mapping 
procedure. 
7.5 
Fine 
localization 
models 
7.5.1 
Rack/holder/tray 
model 
Description 


• 
Rack: 
moves 
with 
the 
KMP 
(also 
referred 
to 
as 
shelf). 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
103/190

<!-- export-segment: 104 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-74: 
Rack 


• 
Holder: 
fixed 
position 
(also 
referred 
to 
as 
bracket). 
Fig. 
7-75: 
Holder 


• 
Tray: 
moves 
with 
the 
KMP. 
The 
KMP 
carries 
a 
tray 
and 
put 
it 
on 
a 
holder. 
104/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 105 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-76: 
Tray 


Model 
management 


The 
model 
management 
interface 
can 
be 
found 
under 
Navigation 
> 
Location 
> 
RackModel. 



Fig. 
7-77: 
Model 
management 


Function 
Description 
Querying 
the 
existing 
models 
Click 
Get 
Model 
from 
PC 
and 
select 
the 
local 
storage 
folder. 
KUKA.AMR 
Suite 
lists 
the 
models 
in 
that 
folder. 
The 
column 
“In 
AMR 
or 
Host 
Device” 
indicates 
whether 
the 
model 
is 
in 
the 
local 
PC 
(“Host 
Device”) 
or 
in 
the 
KMP 
(IP 
address). 
To 
list 
the 
models 
in 
the 
selected 
KMP, 
click 
Get 
Model 
from 
AMR. 
KUKA.AMR 
Suite 
lists 
the 
models 
in 
the 
KMP. 
To 
clear 
the 
list, 
click 
Clear 
list. 
Uploading 
a 
model 
to 
the 
AMR 
A 
model 
stored 
in 
the 
local 
PC 
can 
be 
uploaded 
to 
KMP 
by 
clicking 
the 
Upload 
button 
in 
its 
row. 
Downloading 
a 
model 
to 
the 
local 
PC 
A 
model 
stored 
in 
the 
KMP 
can 
be 
downloaded 
to 
the 
local 
PC 
by 
clicking 
the 
Download 
button 
in 
its 
row. 
Deleting 
a 
model 
A 
model, 
regardless 
of 
its 
location, 
can 
be 
deleted 
by 
clicking 
the 
Delete 
button 
in 
its 
row. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
105/190

<!-- export-segment: 106 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 


Function 


Description 


Displaying 
mod-

Clicking 
the 
Edit 
button 
in 
a 
row 
opens 
the 
Model 
el 
parameters 


Editor 
tab, 
displaying 
the 
selected 
model’s 
parameters. 
Clicking 
the 
Draw 
button 
in 
this 
tab 
shows 
a 
graphical 
representation 
of 
the 
model: 


• 
The 
green 
rectangles 
represent 
the 
Free 
Space 
area. 
• 
The 
black 
rectangles 
represent 
the 
legs 
of 
the 
rack/holder 
at 
the 
KMP’s 
LiDAR 
plane. 
• 
The 
red 
dotted 
circles 
represent 
the 
leg 
filters. 
These 
circles 
cover 
the 
model 
legs 
at 
the 
LiDAR 
plane 
when 
the 
lift 
is 
up. 
• 
A 
black 
square 
at 
the 
center 
of 
the 
model 
indicates 
the 
existence 
of 
a 
QR 
code 
beneath 
the 
rack. 
• 
The 
light 
gray 
X 
and 
Y 
axes 
represent 
the 
model 
coordinate 
system. 
• 
The 
red 
and 
blue 
axes 
represent 
the 
offset 
position 
of 
the 
KMP 
after 
entering 
the 
rack 
or 
holder. 
• 
The 
light 
gray 
rectangle 
represents 
the 
position 
of 
the 
KMP 
when 
approaching 
the 
rack/holders. 
Batch 
uploading 


1. 
Query 
the 
existing 
models 
in 
the 
local 
PC. 
models 
to 
KMPs 


2. 
Select 
the 
model 
files 
to 
be 
uploaded. 
3. 
Click 
the 
Batch 
Upload 
button, 
and 
a 
dialog 
will 
pop 
up. 
4. 
Click 
Load 
IP 
from 
the 
AMRs 
list 
on 
the 
left, 
select 
the 
KMPs 
to 
which 
the 
selected 
models 
will 
be 
uploaded 
to. 
5. 
Click 
confirm. 
A 
window 
will 
pop 
up, 
displaying 
the 
progress. 
Click 
the 
two 
triangle 
icons 
in 
the 
interface 
to 
enlarge 
the 
visualization. 



Fig. 
7-78: 
Querying 
a 
rack 
model 


106/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 107 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-79: 
Rack 
model 
parameters 



Fig. 
7-80: 
Enlarged 
visualization 



Fig. 
7-81: 
Batch 
uploading 
models 
to 
KMPs 


Model 
Coordinate 
System 
(CS) 


The 
Model 
Coordinate 
System 
is 
defined 
as 
follows: 


• 
The 
center 
of 
the 
CS 
is 
at 
the 
center 
of 
the 
model. 
• 
The 
X 
axis 
is 
along 
the 
long 
side 
of 
the 
rack/holder. 
• 
The 
Y 
axis 
is 
along 
the 
short 
side 
of 
the 
rack/holder. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
107/190

<!-- export-segment: 108 -->

Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 


KUKA.AMR 
Suite 
automatically 
adjusts 
the 
reference 
coordinate 
systems 
depending 
on 
which 
side 
the 
KMP 
is 
approaching 
the 
rack/holder. 


The 
shape 
of 
the 
model 
must 
be 
a 
rectangle 
(including 
a 
square). 



Fig. 
7-82: 
Model 
coordinate 
system 
Creating 
or 
editing 
a 
model 
The 
model 
edition 
page 
can 
be 
found 
under: 
Navigation 
> 
Location 
> 
RackModel 
> 
Model 
Editor. 



Fig. 
7-83: 
Rack/holder/tray 
Model 
Editor 



Fig. 
7-84: 
Coordinates 
of 
key 
points 
used 
for 
rack 
detection 


108/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 109 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-85: 
Leg 
filter 


Parameter 
Description 
Notes 
Model 
Type 
Physical 
type 
of 
the 
model: 
• 
storage 
rack 
• 
holder 
• 
tray 
Approach 
Di-Side 
from 
which 
the 
KMP 
is 
to 
approach 
the 
rection 
rack/holder: 
• 
Both 
sides: 
Approach 
directions 
are 
0°,90°,180°,-90°. 
• 
Longer 
sides: 
Approach 
directions 
are 
90°,-90°. 
• 
Shorter 
sides: 
Approach 
directions 
are 
0°,180°. 
• 
Approach 
directions 
are 
expressed 
in 
model 
coordinate 
system. 
• 
Only 
for 
rack 
models. 
Geometry 
Geometric 
features: 
If 
“Standard” 
is 
selected, 
the 
Type 
• 
Standard: 
Rectangular 
model 
with 
four 
legs 
• 
Irregular 
coordinate 
parameters 
of 
the 
key 
points 
of 
the 
model 
can 
be 
automatically 
generated, 
determined 
by 
the 
length 
and 
width 
of 
the 
rack, 
and 
the 
length 
and 
width 
of 
each 
leg. 
Note 
that 
in 
this 
model, 
the 
legs 
are 
assumed 
to 
be 
in 
the 
corners 
of 
the 
rectangle. 
If 
“Irregular” 
is 
selected, 
the 
coordinate 
parameters 
of 
the 
key 
points 
of 
the 
rack 
need 
to 
be 
manually 
entered. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
109/190

<!-- export-segment: 110 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 


Parameter 
Description 
Notes 
Feature 
Mini• 
Auto 
generated 
feature 
minimum 
distance: 
This 
can 
only 
be 
edited 
by 
mum 
Dis-This 
setting 
is 
automatically 
generated 
trained 
personnel. 
tance 
based 
on 
each 
Leg 
shape 
and 
size. 
• 
Force 
set 
feature 
minimum 
distance: 
This 
setting 
can 
be 
edited 
by 
trained 
personnel. 
‒By 
default, 
its 
value 
is 
shown 
as 
‘-’ 
symbol, 
that 
means 
this 
setting 
does 
not 
take 
effect. 
Unit: 
mm 
Sample 
Resolution 
Recommended 
default:10 
mm. 
Unit: 
mm 
This 
can 
only 
be 
edited 
by 
trained 
personnel. 
File 
Name 
Name 
of 
the 
model 
file 
(xml 
extension) 
This 
is 
the 
name 
that 
needs 
to 
be 
entered 
in 
KUKA.AMR 
Fleet. 
Example: 
If 
the 
model 
file 
name 
is 
rack_demo.xml, 
then 
the 
Model 
Name 
entered 
in 
KUKA.AMR 
Fleet 
should 
be 
rack_demo. 
Holder 
Angle 
Orientation 
angle 
of 
the 
holder 
model 
coordinate 
system 
in 
the 
MAP 
coordinate 
system. 
Range: 
-π 
to 
π 
Unit: 
rad 
Only 
for 
holder 
types. 
Model 
Length 
Model 
Width 
From 
leg 
to 
leg, 
refer 
to 
(>>> 
Fig. 
7-88). 
Total 
length 
in 
KUKA.AMR 
Fleet. 
Legs 
param 
“LEG_X_Size” 
refers 
to 
the 
side 
size 
of 
the 
legs 
along 
the 
long 
side 
of 
the 
rack 
(X-axis 
direction). 
Leg_Y_size: 
refers 
to 
the 
side 
size 
of 
the 
legs 
along 
the 
short 
side 
of 
the 
rack 
(Y-axis 
direction). 
KMP 
Offset 
KMP 
goal 
position 
and 
orientation 
represented 
in 
the 
model 
coordinate 
frame 
when 
the 
KMP 
moves 
under 
the 
rack, 
or 
inside 
a 
holder. 
If 
there 
is 
a 
Ground 
QR 
Code 
set 
up 
at 
the 
station, 
then 
the 
final 
goal 
position 
and 
orientation 
of 
the 
KMP 
is 
specified 
by 
the 
“Offset 
to 
Ground 
QR” 
parameters. 
Offset 
to 
KMP 
goal 
position 
and 
orientation 
represen-If 
the 
values 
of 
X, 
Y, 
Theta 
Ground 
QR 
ted 
in 
the 
Ground 
QR 
coordinate 
frame 
if 
there 
is 
a 
Ground 
QR 
Code 
set 
up 
at 
this 
station. 
Restriction: 
• 
X: 
-50 
mm 
~ 
50 
mm. 
Unit: 
mm. 
Must 
be 
integer. 
• 
Y: 
-50 
mm 
~ 
50 
mm. 
Unit: 
mm. 
Must 
be 
integer. 
• 
Theta: 
-180.0° 
~ 
180.0°. 
Unit: 
degree. 
are 
all 
zero, 
then 
the 
KMP 
goal 
position 
relative 
to 
the 
Ground 
QR 
is 
(0, 
0), 
and 
the 
KMP 
goal 
orientation 
is 
aligned 
with 
the 
moving 
in 
direction. 
For 
KUKA.AMR 
OS 
V2.3.4.HF3 
or 
later 
version. 


110/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 111 -->

KUKA.AMR 
Suite 
2.4 


Parameter 


Coordinates 
of 
Key 
Points 
Used 
for 
Rack 
Detection 


Description 


Free 
Space: 
Description: 


• 
Free 
Space 
refers 
to 
the 
obstacle 
free 
space 
inside 
the 
legs. 
It 
is 
a 
polygon 
with 
no 
limit 
on 
the 
number 
of 
vertices. 
However, 
its 
shape 
must 
be 
a 
convex. 
• 
The 
Free 
Space 
recorded 
in 
the 
model 
is 
used 
for 
model 
detection. 
The 
detection 
algorithm 
will 
report 
a 
detection 
failure 
if 
there 
are 
point 
clouds 
inside 
the 
Free 
Space 
area. 
• 
It 
is 
not 
related 
with 
the 
safety 
function. 
• 
The 
vertices 
should 
be 
filled 
in 
a 
clockwise 
or 
counterclockwise 
order. 
• 
The 
Free 
Space 
must 
be 
located 
inside 
all 
legs 
(the 
distance 
from 
the 
nearest 
leg 
is 
recommended 
to 
be 
no 
less 
than 
50mm). 
Actions: 


• 
Click 
Add 
Point 
to 
add 
new 
points. 
• 
Select 
a 
cell 
and 
double-click 
the 
left 
button 
to 
edit 
it. 
Leg: 
Description: 


• 
A 
leg 
is 
a 
polygon 
with 
no 
limit 
on 
the 
number 
of 
vertices. 
For 
example, 
two 
points 
representing 
a 
line 
segment, 
three 
points 
representing 
a 
triangle, 
four 
points 
representing 
a 
quadrilateral, 
etc. 
• 
The 
vertices 
should 
be 
filled 
in 
a 
clockwise 
or 
counterclockwise 
order. 
Actions: 


• 
Click 
Add 
Leg 
to 
add 
a 
new 
leg. 
• 
Select 
a 
cell 
and 
double-click 
with 
the 
left 
button 
to 
edit 
it. 
• 
Select 
a 
cell 
and 
right-click 
to 
select 
whether 
to 
delete 
the 
entire 
leg. 
Notes 


1. 
Measure 
the 
data 
on 
the 
laser 
scanning 
plane. 
2. 
If 
“Standard” 
is 
selected, 
the 
coordinates 
of 
each 
Leg 
vertex, 
and 
coordinates 
of 
Free 
Space 
vertex 
in 
tab 
page 
“Coordinates 
of 
Key 
Points 
Used 
for 
Rack 
Detection” 
can 
be 
automatically 
generated. 
Leg 
Filter 
can 
also 
be 
automatically 
generated. 
These 
are 
determined 
by 
the 
length 
and 
width 
of 
the 
model, 
the 
length 
and 
width 
of 
each 
leg. 
Note 
that 
in 
this 
model, 
the 
legs 
are 
assumed 
to 
be 
in 
the 
corners 
of 
the 
rectangle. 
3. 
If 
“Irregular” 
is 
selected, 
the 
coordinates 
of 
each 
Leg 
vertex 
in 
tab 
page 
“Coordinates 
of 
Key 
Points 
Used 
for 
Rack 
Detection” 
need 
to 
be 
manually 
entered. 
And 
then 
Free 
Space 
and 
Leg 
Filter 
can 
be 
automatically 
generated. 
Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
111/190

<!-- export-segment: 112 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 


Parameter 
Description 
Notes 
Leg 
Filter 
• 
X, 
Y 
represents 
the 
center 
of 
the 
Leg 
Filter 
circle. 
• 
Diameter 
represents 
the 
diameter 
of 
the 
Leg 
Filter 
circle. 
It 
should 
be 
about 
50-100mm 
larger 
than 
the 
actual 
outer 
circle 
diameter. 
Refer 
to 
(>>> 
Fig. 
7-86). 
• 
If 
the 
rack 
legs 
scanned 
by 
the 
laser 
scanning 
plane 
after 
the 
KMP 
lifts 
the 
rack 
are 
squares, 
then 
X, 
Y, 
and 
Diameter 
should 
be 
filled 
in 
based 
on 
the 
coordinates 
and 
diameter 
of 
the 
envelope 
circle 
of 
the 
square. 
• 
If 
the 
laser 
scanning 
plane 
scans 
the 
fixed 
wheel 
on 
the 
leg 
of 
the 
rack 
after 
the 
KMP 
lifts 
the 
rack, 
then 
X, 
Y, 
and 
Diameter 
should 
be 
filled 
in 
based 
on 
the 
coordinates 
and 
diameter 
of 
the 
envelope 
circle 
of 
the 
fixed 
wheel. 
• 
If 
the 
laser 
scanning 
plane 
scans 
the 
swinging 
universal 
wheels 
on 
the 
legs 
of 
the 
rack, 
then 
X, 
Y, 
and 
Diameter 
should 
be 
filled 
with 
based 
on 
all 
the 
envelope 
circles 
that 
can 
be 
reached 
by 
the 
universal 
wheels. 
Actions: 
• 
Select 
a 
cell 
and 
double-click 
the 
left 
button 
to 
edit 
it. 
• 
Please 
measure 
the 
data 
on 
the 
laser 
scanning 
plane 
after 
KMP 
lifts 
the 
rack. 
• 
Only 
for 
rack. 
• 
No 
cells 
are 
allowed 
to 
have 
blank 
data. 
• 
Leg 
Filter 
can 
be 
automatically 
generated 
by 
the 
Leg 
vertices 
coordinates. 
However, 
the 
leg 
shape 
and 
size 
may 
be 
different 
at 
different 
heights 
(>>> 
Fig. 
7-86), 
user 
need 
to 
check 
if 
it 
is 
correct. 
4. 
Draw 
button 
Visualize 
the 
model. 
Save 
button 
Save 
the 
model 
file 
to 
the 
user-selected 
folder 
in 
the 
local 
PC. 
To 
upload 
to 
the 
KMP, 
select 
the 
KMP 
and 
click 
“Upload” 
from 
the 
“model 
list” 
page. 


Leg 
filter 
illustration 


Rack 
data: 


Length 


1500 
mm 


Width 


1000 
mm 


Leg 
X 
size 
100 
mm 
Leg 
Y 
size 
80 
mm 
Filter 
parameters 
for 
the 
leg 
1: 
X 
-700 
mm 
Y 
460 
mm 
Diameter 
180 
mm 



The 
diameter 
should 
be 
50 
to 
100 
mm 
larger 
than 
the 
actual 
circumscribed 
circle 
diameter: 
√(100∗100+80∗80)+50 ≈180 
(mm) 


112/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 113 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
7-86: 
The 
scanning 
plane 
of 
the 
laser 
scanners 
used 
for 
Rack 
Filter 


1 
Leg 
1 
2 
Leg 
2 
3 
Leg 
3 
4 
Leg 
4 


The 
following 
figure 
shows 
other 
cases 
about 
the 
scanning 
plane 
of 
the 
laser 
scanners 
when 
the 
KMP 
lifts 
up 
a 
rack. 
Diameter 
of 
the 
leg 
filter 
= 
actual 
diameter 
+ 
50 
mm 



Fig. 
7-87: 
Other 
cases 
about 
the 
scanning 
planes 


1 
Rectangular 
leg 
2 
Normal 
wheel 
3 
Caster 
4 
Actual 
diameter 


Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
113/190

<!-- export-segment: 114 -->

KUKA.AMR 
Suite 
2.4 


Rack 
top 
overhangs 
rack 
legs 


Navigation 
commissioning 



Fig. 
7-88: 
Front 
view 


1 
Model 
width 
(mm), 
entered 
in 
KUKA.AMR 
Suite 



Fig. 
7-89: 
Side 
view 


1 
Model 
length 
(mm), 
entered 
in 
KUKA.AMR 
Suite 


114/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 115 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
7-90: 
Top 
view 


1 
Rack 
width, 
entered 
in 
KUKA.AMR 
Fleet 
2 
Model 
width 
(mm), 
entered 
in 
KUKA.AMR 
Suite 
3 
Rack 
length, 
entered 
in 
KUKA.AMR 
Fleet 
4 
Model 
length 
(mm), 
entered 
in 
KUKA.AMR 
Suite 


7.5.1.1 
Examples 
Creating 
a 
standard 
rack 
model 


Rack 
data: 


• 
The 
rack 
is 
1500 
mm 
long 
and 
1000 
mm 
wide, 
with 
each 
leg 
having 
a 
side 
length 
of 
100 
mm 
along 
the 
long 
side 
of 
the 
rack 
and 
a 
side 
length 
of 
80 
mm 
along 
the 
short 
side 
of 
the 
rack. 
• 
A 
QR 
code 
is 
affixed 
to 
the 
bottom 
of 
the 
rack. 
The 
X-axis 
direction 
of 
the 
QR 
code 
must 
be 
along 
the 
long 
side 
of 
the 
rack. 
• 
The 
KMP 
is 
required 
to 
be 
able 
to 
detect 
and 
enter 
the 
rack 
when 
facing 
both 
the 
long 
and 
short 
sides 
of 
the 
rack. 
• 
The 
KMP 
is 
required 
to 
be 
in 
the 
center 
of 
the 
rack 
after 
entering. 
The 
information 
to 
be 
filled 
in 
on 
the 
interface 
is 
as 
follows: 
Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
115/190

<!-- export-segment: 116 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-91: 
Parameters 
of 
a 
standard 
rack 


NOTICE
• 
Data 
in 
the 
tab 
page 
“Coordinates 
of 
Key 
Points 
Used 
for 
Rack 
Detection” 
will 
be 
automatically 
generated. 
No 
need 
for 
manual 
input. 
• 
Data 
in 
the 
tab 
page 
“Leg 
Filter” 
will 
be 
automatically 
generated. 
However, 
manual 
confirmation 
is 
required 
if 
it 
is 
correct. 
Creating 
an 
irregular 
rack 
model 


Rack 
data: 


• 
A 
rack 
with 
a 
length 
of 
1500 
mm 
and 
a 
width 
of 
1000 
mm. 
• 
A 
QR 
code 
is 
affixed 
to 
the 
bottom 
of 
the 
rack. 
The 
X-axis 
direction 
of 
the 
QR 
code 
must 
be 
along 
the 
long 
side 
of 
the 
rack. 
• 
The 
KMP 
is 
required 
to 
be 
able 
to 
detect 
and 
enter 
the 
rack 
when 
facing 
both 
the 
long 
and 
short 
sides 
of 
the 
rack. 
• 
The 
KMP 
is 
required 
to 
be 
in 
the 
center 
of 
the 
rack 
after 
entering. 
• 
The 
rack 
has 
five 
legs. 
Four 
of 
the 
legs 
are 
rectangular 
and 
the 
remaining 
leg 
is 
triangular. 
Fig. 
7-92: 
Irregular 
model 


The 
information 
to 
be 
entered 
is 
as 
follows: 


116/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 117 -->

KUKA.AMR 
Suite 
2.4 


Navigationcommissioning
Fig. 
7-93: 
Parameters 
of 
an 
irregular 
rack 



Fig. 
7-94: 
Coordinates 
of 
key 
points 
used 
for 
rack 
detection 



Fig. 
7-95: 
Leg 
filter 


7.5.1.2 
Use 
cases 
Case 
1: 
Querying 
models 
on 
the 
KMP 
1. 
Select 
the 
desired 
KMP. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
117/190

<!-- export-segment: 118 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 


2. 
Navigate 
to 
Navigation 
> 
Location 
> 
RackModel 
> 
Model 
List 
Tab 
Page, 
and 
click 
Get 
Model 
to 
query 
the 
model 
files 
from 
the 
KMP 
and 
the 
local 
device. 
Refer 
to 
(>>> 
7.5.1 
"Rack/holder/tray 
model" 
Page 
103). 
3. 
Click 
Select 
to 
select 
the 
desired 
mode. 
The 
Model 
Editor 
page 
is 
opened. 
4. 
Click 
Draw. 
A 
diagram 
of 
the 
selected 
model 
is 
drawn. 
Case 
2: 
Editing 
a 
model 
on 
the 
KMP 


1. 
Select 
the 
desired 
KMP. 
2. 
Navigate 
to 
Navigation 
> 
Location 
> 
RackModel 
> 
Model 
List 
Tab 
Page, 
and 
click 
Get 
Model 
to 
query 
the 
model 
files 
from 
the 
KMP 
and 
the 
local 
device. 
Refer 
to 
(>>> 
7.5.1 
"Rack/holder/tray 
model" 
Page 
103). 
3. 
Click 
Select 
to 
select 
the 
desired 
mode. 
The 
Model 
Editor 
page 
is 
opened. 
4. 
Click 
Draw. 
A 
diagram 
of 
the 
selected 
model 
is 
drawn. 
5. 
Edit 
the 
model 
as 
desired. 
6. 
Click 
Draw 
to 
update 
the 
model. 
7. 
Click 
Save. 
The 
model 
is 
saved 
to 
the 
local 
PC. 
8. 
Click 
Get 
Model 
in 
the 
Model 
List 
page. 
9. 
Select 
the 
desired 
row 
and 
click 
Upload. 
Case 
3: 
Creating 
a 
new 
model 


1. 
Navigate 
to 
Navigation 
> 
Location 
> 
RackModel 
> 
Model 
Editor. 
2. 
Open 
a 
model 
for 
editing. 
3. 
Edit 
File 
Name. 
4. 
Click 
Save 
to 
save 
the 
model 
to 
the 
local 
PC. 
Case 
4: 
Querying 
models 
on 
local 
devices 


1. 
Navigate 
to 
Navigation 
> 
Location 
> 
RackModel 
> 
Model 
List 
Tab 
Page, 
and 
click 
Get 
Model 
to 
query 
the 
model 
files 
from 
the 
KMP 
and 
the 
local 
device. 
Refer 
to 
(>>> 
7.5.1 
"Rack/holder/tray 
model" 
Page 
103). 
2. 
Click 
Select 
to 
select 
the 
desired 
mode. 
The 
Model 
Editor 
page 
is 
opened. 
3. 
Click 
Draw. 
A 
diagram 
of 
the 
selected 
model 
is 
drawn. 
Case 
5: 
Synchronizing 
local 
models 
with 
the 
KMP 


1. 
Navigate 
to 
Navigation 
> 
Location 
> 
RackModel 
> 
Model 
List 
Tab 
Page, 
and 
click 
Get 
Model 
to 
query 
the 
model 
files 
from 
the 
KMP 
and 
the 
local 
device. 
Refer 
to 
(>>> 
7.5.1 
"Rack/holder/tray 
model" 
Page 
103). 
2. 
Select 
the 
desired 
KMP. 
3. 
Select 
the 
desired 
local 
model. 
4. 
Click 
Upload. 
Case 
6: 
Downloading 
models 
from 
the 
KMP 
to 
the 
local 
device 


1. 
Select 
the 
desired 
KMP. 
2. 
Navigate 
to 
Navigation 
> 
Location 
> 
RackModel 
> 
Model 
List 
Tab 
Page, 
and 
click 
Get 
Model 
to 
query 
the 
model 
files 
from 
the 
KMP 
and 
118/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 119 -->

KUKA.AMR 
Suite 
2.4 


the 
local 
device. 
Refer 
to 
(>>> 
7.5.1 
"Rack/holder/tray 
model" 


Page 
103). 


3. 
Select 
the 
desired 
model 
on 
the 
KMP. 
4. 
Click 
Download. 
Storage 
path 
of 
local 
model 
files 


When 
KUKA.AMR 
Suite 
queries 
the 
models 
on 
local 
devices, 
it 
only 
queries 
the 
selected 
directory. 
It 
is 
recommended 
that 
users 
specify 
a 
single 
folder 
to 
store 
model 
data. 


7.5.2 
Reflective 
sticker 
models 
Description 


Reflective 
stickers 
can 
be 
used 
to 
provide 
faster 
and 
more 
accurate 
fine 
localization. 
This 
is 
due 
to 
their 
high-intensity 
reflectivity. 
Information 
about 
deploying 
reflective 
stickers 
can 
be 
found 
in 
the 
deployment 
document. 


For 
enhanced 
accuracy, 
additional 
reflective 
stickers 
can 
be 
used 
in 
the 
hind 
legs 
of 
the 
bracket 
or 
rack. 
The 
front 
stickers 
guide 
the 
KMP 
into 
the 
rack/bracket 
while 
the 
rear 
stickers 
determine 
its 
final 
position. 



Fig. 
7-96: 
Reflective 
sticker 


1 
Reflective 
sticker 


Model 
Coordinate 
System 
(CS) 


• 
The 
additional 
reflective 
stickers 
shown 
on 
the 
inner 
side 
of 
the 
rear 
support 
legs 
are 
optional. 
• 
Recognition 
of 
the 
additional 
reflective 
stickers 
on 
the 
inner 
side 
of 
the 
rear 
support 
leg 
is 
supported 
starting 
from 
KUKA.AMR 
OS 
V2.4.1. 
• 
The 
following 
figures 
show 
that 
the 
reflective 
stickers 
are 
attached 
on 
both 
sides. 
In 
practice, 
they 
can 
be 
attached 
to 
only 
one 
side. 
• 
When 
there 
are 
additional 
reflective 
stickers 
on 
the 
inner 
side 
of 
the 
rear 
support 
leg, 
the 
priority 
of 
KMP 
offset 
expressed 
in 
the 
additional 
reflector 
frame 
is 
higher 
than 
the 
KMP 
offset 
expressed 
in 
the 
reflector 
frame. 
Reflector 
frame 


When 
the 
KMP 
is 
at 
the 
detection 
point, 
the 
Reflector 
Frame 
is 
defined 
by 
the 
reflective 
stickers 
on 
the 
front 
support 
legs 
that 
the 
KMP 
is 
facing. 


• 
Origin 
of 
the 
coordinate 
system: 
The 
center 
position 
between 
the 
two 
reflective 
stickers. 
• 
X-axis 
of 
the 
coordinate 
system: 
Perpendicular 
to 
the 
plane 
of 
the 
reflective 
stickers, 
pointing 
towards 
the 
inside 
of 
the 
bracket/rack. 
• 
Y-axis 
of 
the 
coordinate 
system: 
On 
the 
plane 
of 
the 
reflective 
stickers, 
pointing 
to 
the 
left. 
Additional 
reflector 
frame 


Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
119/190

<!-- export-segment: 120 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 


When 
the 
KMP 
is 
at 
the 
detection 
point, 
the 
Additional 
Reflector 
Frame 
is 
defined 
by 
the 
reflective 
stickers 
on 
the 
rear 
support 
legs. 


• 
Origin 
of 
the 
coordinate 
system: 
The 
center 
position 
between 
the 
two 
additional 
reflective 
stickers. 
• 
X-axis 
of 
the 
coordinate 
system: 
Perpendicular 
to 
the 
plane 
of 
the 
additional 
reflective 
stickers, 
pointing 
towards 
the 
outside 
of 
the 
bracket/ 
rack. 
• 
Y-axis 
of 
the 
coordinate 
system: 
On 
the 
plane 
of 
the 
additional 
reflective 
stickers, 
pointing 
to 
the 
left. 
Fig. 
7-97: 
Reflective 
sticker 
attached 
to 
one 
side 
of 
a 
bracket 
or 
a 
rack 



Fig. 
7-98: 
Reflective 
sticker 
attached 
to 
another 
side 
of 
a 
bracket 
or 
a 
rack 


Model 
management 


The 
reflective 
sticker 
model 
management 
interface 
can 
be 
found 
under 
Navigation 
> 
Location 
> 
ReflectiveSticker. 


120/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 121 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
7-99: 
Reflective 
sticker 
model 
management 
page 


Function 


Description 


Querying 
the 


Click 
Get 
Model 
from 
PC 
and 
select 
the 
local 
storexisting 
models 


age 
folder. 
KUKA.AMR 
Suite 
lists 
the 
models 
in 
that 
folder. 
The 
column 
“In 
AMR 
or 
Host 
Device” 
indicates 
whether 
the 
model 
is 
in 
the 
local 
PC 
(“Host 
Device”) 
or 
in 
the 
KMP 
(IP 
address). 


To 
list 
the 
models 
in 
the 
selected 
KMP, 
click 
“Get 
Model 
from 
AMR”. 
KUKA.AMR 
Suite 
lists 
the 
models 
in 
the 
KMP. 


To 
clear 
the 
list, 
click 
Clear 
list. 


Uploading 
a 


A 
model 
stored 
in 
the 
local 
PC 
can 
be 
uploaded 
to 
model 
to 
the 


KMP 
by 
clicking 
the 
Upload 
button 
in 
its 
row. 
AMR 


Downloading 
a 


A 
model 
stored 
in 
the 
KMP 
can 
be 
downloaded 
to 
model 
to 
the 
lo-

the 
local 
PC 
by 
clicking 
the 
Download 
button 
in 
its 
cal 
PC 


row. 
Deleting 
a 
mod-

A 
model, 
regardless 
of 
its 
location, 
can 
be 
deleted 
by 
el 


clicking 
the 
Delete 
button 
in 
its 
row. 
Displaying 
mod-

Clicking 
the 
Edit 
button 
in 
a 
row 
opens 
the 
Model 
el 
parameters 


Editor 
tab, 
displaying 
the 
selected 
model’s 
parameters. 
Clicking 
the 
Draw 
button 
in 
this 
tab 
shows 
a 
graphical 
representation 
of 
the 
model: 


• 
The 
orange 
rectangle 
represents 
the 
KMP; 
• 
The 
black 
circle 
is 
center 
of 
the 
closest 
side 
of 
the 
KMP 
to 
the 
reflective 
stickers; 
• 
The 
green 
line 
represents 
the 
effective 
range, 
while 
the 
yellow 
line 
represents 
the 
invalid 
range; 
• 
The 
blue 
squares 
are 
reflective 
stickers 
that 
contain 
width 
information; 
• 
The 
red 
coordinate 
system 
represents 
the 
center 
coordinate 
system 
of 
two 
reflective 
stickers, 
used 
to 
express 
the 
offset 
position; 
• 
Multiple 
sets 
of 
green 
coordinate 
systems 
represent 
offset 
positions. 
Batch 
uploading 


1. 
Query 
the 
existing 
models 
in 
local 
PC. 
models 
to 
KMPs 


2. 
Select 
the 
model 
files 
to 
be 
uploaded. 
3. 
Click 
the 
Batch 
Upload 
button, 
and 
a 
dialog 
will 
pop 
up. 
4. 
Click 
Load 
IP 
from 
the 
AMRs 
list 
on 
the 
left, 
and 
select 
the 
KMPs 
to 
which 
the 
selected 
models 
are 
to 
be 
uploaded 
to. 
5. 
Click 
confirm. 
A 
window 
will 
pop 
up, 
displaying 
the 
progress. 
Navigation 
commissioning 



Click 
the 
two 
triangle 
icons 
in 
the 
interface 
to 
enlarge 
the 
visualization. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
121/190

<!-- export-segment: 122 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-100: 
Reflective 
sticker 
model 



Fig. 
7-101: 
Batch 
uploading 
models 
to 
KMPs 
Creating 
or 
editing 
a 
model 
The 
model 
edition 
page 
can 
be 
found 
under: 
Navigation 
> 
Location 
> 
ReflectiveSticker 
> 
Model 
Editor. 



Fig. 
7-102: 
Reflective 
sticker 
Model 
Editor 


122/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 123 -->

KUKA.AMR 
Suite 
2.4 


1. 
(Optional) 
If 
the 
reflective 
stickers 
are 
attached 
to 
a 
rack, 
create 
a 
rack 
model 
(>>> 
7.5.1 
"Rack/holder/tray 
model" 
Page 
103) 
before 
creating 
the 
reflective 
sticker 
model. 
• 
Check 
the 
"Is 
Rack?" 
confirmation 
box 
and 
click 
the 
Import 
button. 
• 
In 
the 
pop-up 
file 
browser, 
select 
the 
rack 
model 
file. 
In 
the 
case 
that 
reflective 
stickers 
are 
attached 
to 
a 
rack, 
the 
rack 
model 
file 
must 
be 
re-imported 
if 
it 
is 
modified. 
Otherwise, 
a 
failure 
message 
will 
appear 
when 
saving. 
• 
To 
re-import 
a 
rack 
model, 
click 
the 
Delete 
button 
to 
delete 
the 
existing 
rack 
model 
and 
then 
re-import 
the 
modified 
rack 
model. 
2. 
(Optional) 
Edit 
“Offset 
to 
Ground 
QR”. 
Refer 
to 
the 
table 
below. 
3. 
Edit 
the 
length 
and 
width 
information 
of 
the 
model. 
4. 
Edit 
the 
reflective 
sticker 
information 
on 
one 
side 
of 
the 
object. 
The 
specific 
meaning 
of 
each 
field 
can 
be 
referenced 
in 
Figure 
7.5 
7 
and 
Figure 
7.5 
8 
above. 
• 
LiDAR 
Detect 
Min 
Distance 
(mm) 
and 
LiDAR 
Detect 
Max 
Distance 
(mm) 
• 
Reflector 
Width 
(mm) 
• 
Reflector 
Distance 
(mm) 
• 
Default 
Offset 
• 
Special 
Offsets 
for 
Different 
Containers 
(fill 
in 
as 
needed): 
Click 
“Add” 
to 
add 
a 
special 
offset, 
right-click 
and 
select 
“Delete 
Row” 
to 
delete 
a 
special 
offset. 
The 
“Container 
Model” 
should 
be 
the 
container 
model 
file 
name 
with 
the 
.xml 
extension. 
• 
(Optional) 
Additional 
Reflective 
Sticker 
Information 
on 
the 
Second 
Row 
Legs 
‒If 
there 
are 
no 
additional 
reflective 
stickers 
on 
the 
second 
row 
legs, 
do 
not 
check 
the 
"Has 
Additional 
Reflectors?" 
box. 


‒If 
there 
are 
additional 
reflective 
stickers 
on 
the 
second 
row 
legs, 
check 
the 
"Has 
Additional 
Reflectors?" 
box 
and 
then 
fill 
in 
the 
following 
information: 


‒Additional 
Reflector 
Width 
(mm) 
‒Additional 
Reflector 
Distance 
(mm) 
‒Pose 
of 
Additional 
Reflector 
Frame 
in 
Reflector 
Frame 
‒Click 
the 
"Generate 
Offsets" 
button 
to 
automatically 
gener


ate 
the 
default 
and 
special 
offsets 
expressed 
in 
the 
addi


tional 
reflective 
sticker 
coordinate 
system. 


‒Adjust 
the 
automatically 
generated 
default 
and 
special 
offsets 
as 
needed. 
(If 
there 
are 
additional 
reflective 
stickers 
on 
the 
inner 
side 
of 
the 
rear 
support 
legs, 
the 
final 
position 
of 
the 
KMP 
is 
the 
offset 
expressed 
in 
the 
additional 
reflective 
sticker 
coordinate 
system.) 


5. 
Click 
the 
Draw 
button 
to 
visualize 
the 
reflective 
sticker 
model 
information 
on 
this 
side. 
6. 
(Optional) 
Edit 
the 
reflective 
sticker 
information 
on 
the 
other 
side 
of 
the 
object. 
The 
specific 
meaning 
of 
each 
field 
can 
be 
referenced 
in 
Figure 
7.5 
7 
and 
Figure 
7.5 
8 
above. 
7. 
Edit 
the 
model 
file 
name, 
click 
Save, 
and 
select 
a 
local 
folder 
in 
the 
pop-up 
file 
browser 
to 
save 
the 
model 
file. 
• 
The 
model 
file 
name 
should 
consist 
of 
English 
letters, 
numbers, 
and 
underscores, 
and 
the 
file 
extension 
must 
be 
.xml. 
Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
123/190

<!-- export-segment: 124 -->

Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 


• 
For 
the 
case 
that 
creating 
a 
reflective 
sticker 
model 
for 
a 
rack, 
the 
model 
file 
must 
be 
saved 
in 
the 
same 
local 
folder 
as 
the 
rack 
model. 
Parameter 


Description 


File 
Name 


Name 
of 
the 
model. 
It 
can 
contain 
letters, 
numbers, 
and 
underscores. 


File 
extension: 
.xml 


Note: 
This 
is 
the 
name 
to 
enter 
in 
KUKA.AMR 
Fleet. 
For 
example, 
if 
the 
model 
file 
name 
is 
RackReflect_
demo.xml, 
then 
the 
Model 
Name 
entered 
in 
KUKA.AMR 
Fleet 
must 
be 
RackReflect_demo. 


Is 
Rack? 


If 
checked, 
a 
rack 
model 
must 
be 
imported. 
Offset 
to 


When 
KMP 
enters 
a 
bracket, 
its 
goal 
position 
and 
ori-
Ground 
QR 


entation 
represented 
in 
the 
Ground 
QR 
coordinate 
frame 
if 
there 
is 
a 
Ground 
QR 
Code 
set 
up 
at 
this 
station. 


Notes: 
Restriction 


• 
X: 
-50mm 
~ 
50mm. 
Unit: 
mm. 
Must 
be 
integer. 
• 
Y: 
-50mm 
~ 
50mm. 
Unit: 
mm. 
Must 
be 
integer. 
• 
Theta: 
-180.0° 
~ 
180.0°. 
Unit: 
degree. 
If 
the 
values 
of 
X, 
Y, 
Theta 
are 
all 
zero, 
then 
the 
KMP 
goal 
position 
relative 
to 
the 
Ground 
QR 
is 
(0, 
0), 
and 
the 
KMP 
goal 
orientation 
is 
aligned 
with 
the 
moving 
in 
direction. 


For 
KUKA.AMR 
OS 
V2.3.4.HF3 
or 
later. 


Priority 
of 
KMP 
goal 
poses, 
from 
lowest 
to 
highest: 


• 
Default 
Offset 
• 
Special 
Offsets 
for 
Different 
Containers 
• 
Offset 
to 
Ground 
QR 
LiDAR 
Detect 


Minimum 
and 
maximum 
detection 
distances. 
Min 
Distance, 


When 
the 
KMP 
is 
at 
the 
detection 
node, 
only 
the 
re-
LiDAR 
Detect 


flective 
stickers 
within 
this 
range 
are 
considered. 
The 
Max 
Distance 


distances 
are 
measured 
from 
the 
center 
of 
the 
sticker 
to 
the 
LiDAR 
of 
the 
KMP. 


Unit: 
mm 
Reflector 
Width 


The 
width 
of 
the 
reflector 
at 
the 
LiDAR 
scanning 
plane. 


Unit: 
mm 
Reflector 
Dis-

The 
distance 
between 
the 
centers 
of 
the 
reflectors 
at 
tance 


the 
LiDAR 
scanning 
plane. 


Unit: 
mm 


124/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 125 -->

KUKA.AMR 
Suite 
2.4 


Parameter 


Default 
Offset 


Special 
Offsets 
for 
Different 
Containers 


Additional 
Reflectors 


Additional 
Reflector 
Width 


Additional 
Reflector 
Distance 


Pose 
of 
Additional 
Reflector 
Frame 
in 
Reflector 
Frame 


Default 
Offset 
and 
Special 
Offsets 
in 
the 
Additional 
Reflector 
Frame 


Description 


Default 
target 
KMP 
offset 
in 
the 
stickers’ 
CS. 


Note: 


This 
offset 
X 
can 
be 
positive 
(inside 
the 
model) 
or 
negative 


(outside 
the 
model). 


This 
offset 
Y 
can 
be 
positive 
or 
negative. 
Furthermore, 
it 
can 
be 
greater 
than 
half 
the 
reflector’s 
distance. 
This 
allows 
for 
positioning 
outside 
the 
“legs”. 


This 
offset 
can 
be 
positive 
(counter-clockwise) 
or 
negative 
(clockwise). 


Unit: 
mm 


Used 
to 
define 
multiple 
offset 
strategies. 
Each 
strategy 
is 
assigned 
a 
rack 
model 
name. 


Some 
workstations 
handle 
loads 
of 
different 
sizes. 
Hence, 
each 
load 
requires 
different 
offsets. 
With 
the 
offset 
strategy 
the 
user 
can 
assign 
different 
offsets 
for 
different 
container 
models. 


Note: 
The 
“Container 
Model” 
should 
be 
the 
container 
model 
file 
name 
with 
the 
.xml 
extension. 


Additional 
reflective 
stickers 
on 
the 
second 
row 
legs. 


The 
width 
of 
the 
additional 
reflector 
at 
the 
LiDAR 
scanning 
plane. 


Unit: 
mm 


The 
distance 
between 
the 
centers 
of 
the 
additional 
reflectors 
at 
the 
LiDAR 
scanning 
plane. 


Unit: 
mm 


The 
pose 
of 
Additional 
Reflector 
Frame 
relative 
to 
Reflector 
Frame. 


Default 
target 
KMP 
offset 
and 
special 
KMP 
offsets 
for 
different 
containers 
expressed 
in 
the 
Additional 
Reflector 
Frame. 


Note: 
By 
clicking 
“Generate 
Offsets” 
button, 
these 
parameters 
can 
be 
auto-generated 
given 
the 
offsets 
in 
reflector 
frame 
and 
pose 
of 
additional 
reflector 
frame 
in 
reflector 
frame. 
Furthermore, 
these 
auto-generated 
offsets 
can 
be 
tuned 
manually. 


Note: 
If 
there 
are 
additional 
reflective 
stickers 
on 
the 
inner 
side 
of 
the 
rear 
support 
legs, 
the 
final 
position 
of 
the 
KMP 
is 
the 
offset 
expressed 
in 
the 
additional 
reflective 
sticker 
coordinate 
system. 


Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
125/190

<!-- export-segment: 126 -->

Navigation 
commissioning 


KUKA.AMR 
Suite 
2.4 


7.6 
Navigation 
mode 


Currently, 
there 
are 
two 
navigation 
modes: 
Hybrid 
Navigation 
and 
QR 
Navigation. 



Fig. 
7-103: 
Navigation 
mode 
interface 


View 
the 
current 
navigation 
mode 


1. 
Navigate 
to 
Navigation 
> 
app 
> 
NaviMode. 
2. 
Select 
the 
KMP. 
3. 
Click 
GetNavMode, 
the 
current 
navigation 
mode 
is 
shown 
in 
the 
text 
box 
to 
the 
right 
of 
the 
button. 
Switching 
between 
“QR 
Mode” 
and 
“Hybrid 
Navigation” 


1. 
Select 
the 
KMP. 
2. 
Click 
GetNavMode. 
3. 
Click 
SwitchNavMode. 
The 
navigation 
mode 
is 
toggled. 
KUKA.AMR 
OS 
will 
restart 
automatically. 
Click 
GetNavMode 
again 
to 
confirm 
whether 
the 
switch 
was 
successful. 
Viewing 
real-time 
navigation 
mode 


• 
In 
Hybrid 
Navigation 
Mode: 
The 
real-time 
navigation 
mode 
reflects 
the 
actual 
navigation 
method 
currently 
being 
used 
by 
the 
KMP. 
It 
is 
specifically 
shown 
as 
SLAM, 
QR 
or 
Texture. 
For 
example: 
‒When 
the 
KMP 
is 
operating 
in 
a 
QR 
code 
navigation 
area, 
the 
re-
al-time 
navigation 
mode 
displays 
QR. 
‒When 
the 
KMP 
is 
operating 
in 
a 
Texture 
Area, 
the 
real-time 
navigation 
mode 
displays 
Texture. 


• 
In 
QR 
Navigation 
Mode: 
The 
real-time 
navigation 
mode 
displays 
QR 
only. 
7.7 
Safety 
strategy 



Login 
as 
advanced 
user 
to 
perform 
this 
configuration. 
(>>> 
4.2 
"Switch


ing 
between 
regular 
and 
advanced 
user 
interfaces" 
Page 
14) 


Obstacle 
avoidance 
management 


The 
obstacle 
avoidance 
management 
function 
is 
used 
to 
edit 
and 
manage 
safety 
obstacle 
avoidance 
strategies. 


126/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 127 -->

KUKA.AMR 
Suite 
2.4 


Features: 


• 
Importing 
the 
JSON 
file 
of 
safety 
strategies 
generated 
by 
KUKA.AMR 
Fleet. 
• 
Creating 
and 
editing 
a 
safety 
strategy. 
• 
Searching 
for 
safety 
strategies 
based 
on 
conditions. 
• 
Exporting 
the 
JSON 
file 
of 
safety 
strategies. 
Fig. 
7-104: 
Safety 
strategy 
interface 


Operation 


Importing/Exporting 
a 
safety 
strategy 


• 
Import: 
Click 
the 
Import 
button 
and 
select 
a 
JSON 
file 
of 
safety 
strategies. 
Fig. 
7-105: 
Import 
safety 
strategy 


• 
Export: 
Click 
the 
Export 
button 
and 
select 
a 
directory 
to 
save 
the 
JSON 
file 
of 
safety 
strategies. 
Creating 
a 
safety 
strategy 


1. 
Click 
the 
New 
button. 
2. 
In 
the 
editing 
box, 
edit 
the 
KMP 
type, 
code, 
name, 
safety 
distance, 
and 
other 
data. 
The 
code 
and 
name 
must 
be 
unique. 


Navigation 
commissioning 



KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
127/190

<!-- export-segment: 128 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 



Fig. 
7-106: 
Creating 
a 
safety 
strategy 
Editing 
a 
safety 
strategy 


After 
creating 
a 
safety 
strategy, 
the 
following 
operation 
can 
be 
performed: 



Fig. 
7-107: 
Editing 
the 
safety 
strategy 


Button 
Description 
Notes 
Detail 
Check 
detailed 
data. 
Edit 
Modify 
the 
data. 
Code 
and 
name 
could 
not 
modified 
Delete 
Delete 
a 
safety 
strategy. 
Set 
as 
default 
Set 
a 
safety 
strategy 
as 
default 
for 
the 
KMP 
type. 
Only 
one 
default 
safety 
strategy 
can 
exist 
for 
the 
same 
KMP 
type 
Copy 
Copy 
a 
safety 
strategy 
A 
different 
code 
and 
name 
must 
be 
supplied 
Export 
Export 
the 
current 
strategy 
as 
JSON 
file 


Querying 
a 
safety 
strategy 


• 
Edit 
the 
conditions 
and 
click 
the 
Search 
button 
to 
filter 
safety 
strategies 
• 
Click 
the 
Reset 
button 
to 
reset 
the 
conditions 
Fig. 
7-108: 
Querying 
the 
safety 
strategy 


7.8 
Navigation 
map 
After 
creating 
the 
SLAM 
map, 
four 
map 
files 
are 
generated 
in 
the 
KMP. 
These 
map 
files 
have 
the 
same 
name, 
but 
different 
extensions 
(.bin, 
.pgm, 
.yaml, 
and 
.xml). 
When 
downloading 
the 
map 
from 
the 
KMP 
to 
the 
PC, 
or 
when 
uploading 
the 
map 
to 
KUKA.AMR 
Fleet, 
another 
file 
with 
the 
extension 
.png 
is 
generated. 
It 
is 
used 
for 
display 
on 
the 
KUKA.AMR 
Fleet 
interface. 


After 
creating 
a 
ground 
texture 
map, 
three 
other 
map 
files 
are 
generated 
in 
the 
KMP. 
These 
map 
files 
have 
the 
same 
name, 
but 
their 
file 
extensions 
are 
. 
textureArea{id}Bin{subid}, 
. 
posegraphArea{id}, 
. 
textureInfoArea{
id}. 


The 
following 
table 
details 
the 
description 
of 
these 
files. 


128/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 129 -->

KUKA.AMR 
Suite 
2.4 


File 
extension 
File 
description 
Notes 
bin 
The 
original 
mapping 
data. 
When 
extending 
the 
map 
or 
Features, 
the 
KMP 
can 
use 
the 
.bin 
file 
as 
the 
old 
map 
to 
guarantee 
higher 
precision. 
pgm 
The 
map 
that 
can 
be 
directly 
loaded 
and 
used 
by 
the 
KMP. 
yaml 
Map 
information. 
xml 
Feature 
information 
such 
as 
QR 
codes, 
reflective 
columns, 
and 
reflective 
stickers. 
png 
Generated 
from 
pgm, 
used 
for 
display 
on 
the 
KUKA.AMR 
Fleet 
interface. 
textureArea{
id}Bin{ 
subid} 
posegraphArea{
id} 
textureInfoArea{
id} 
These 
map 
files 
are 
created 
when 
creating 
ground 
texture 
maps. 
Id: 
ID 
for 
separate 
texture 
areas. 
Subid: 
sub 
ID 
for 
different 
parts 
of 
one 
texture 
area. 



Fig. 
7-109: 
File 
extension 


NOTICE
Navigation 
commissioning 


When 
extending 
the 
map 
or 
its 
features, 
the 
KMP 
can 
use 
the 
.bin 
file 
as 
the 
old 
map 
to 
guarantee 
a 
higher 
precision. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
129/190

<!-- export-segment: 130 -->

KUKA.AMR 
Suite 
2.4 


Navigation 
commissioning 


130/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 131 -->

KUKA.AMR 
Suite 
2.4 


8 
Deploying 
and 
upgrading 
KUKA.AMR 
OS 


8.1 
Upgrading 
a 
single 
KMP 
KUKA.AMR 
Suite 
can 
be 
used 
to 
deploy 
or 
update 
KUKA.AMR 
OS 
to 
a 
single 
or 
multiple 
KMPs. 
This 
task 
should 
be 
performed 
by 
knowledgeable 
personnel 
only. 


The 
interface 
can 
be 
found 
under 
BaseInfo 
> 
Maintenance 
> 
DeployOS. 



Fig. 
8-1: 
KUKA.AMR 
OS 
deployment 


Procedure 


1. 
Switch 
the 
operating 
mode 
of 
the 
KMR 
to 
DebugMode 
or 
Manual-
Mode. 
2. 
Click 
the 
Select 
button 
to 
select 
the 
target 
KUKA.AMR 
OS 
package 
ZIP 
file 
from 
the 
host 
PC. 
3. 
Click 
the 
RefreshState 
button 
and 
check 
whether 
the 
KMP 
can 
be 
upgraded. 
The 
KMP 
cannot 
be 
upgraded 
if 
it 
is 
in 
an 
abnormal 
state, 
charging 
or 
with 
a 
low 
battery 
level. 
The 
Deployable 
row 
shows 
True 
if 
the 
KMP 
can 
be 
upgraded 
and 
False 
otherwise. 
The 
upgrade 
can 
be 
forced 
by 
checking 
the 
Allowed 
to 
Force 
Deploy 
checkbox. 
4. 
Inspect 
the 
ROS 
Ids 
(rosid) 
of 
all 
KMPs 
within 
the 
same 
local 
network 
to 
ensure 
that 
they 
are 
different. 
If 
not, 
edit 
the 
KMPs’ 
rosid 
parameters. 
The 
ROS 
Ids 
must 
be 
in 
the 
range 
0 
-101 
or 
215 
-232. 


5. 
Inspect 
the 
AMR 
Type 
parameter 
(AmrType) 
to 
ensure 
that 
it 
is 
the 
same 
as 
indicated 
on 
the 
hardware 
nameplate. 
If 
not, 
check 
the 
Edit 
checkbox 
and 
correct 
the 
KMP 
type 
by 
selecting 
the 
correct 
type 
from 
the 
drop-down 
menu. 
6. 
Click 
the 
Deploy 
button. 
The 
upgrade 
process 
starts. 
A 
progress 
bar 
displays 
the 
progress. 
7. 
Once 
the 
upgrade 
process 
is 
finished, 
restart 
the 
KMP 
manually. 
Deploying 
and 
upgrading 
KUKA.AMR 
OS 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
131/190

<!-- export-segment: 132 -->

KUKA.AMR 
Suite 
2.4 


Deploying 
and 
upgrading 
KUKA.AMR 
OS 



Fig. 
8-2: 
Upgrade 
process 


NOTICE
The 
system 
boot 
is 
upgraded 
automatically 
when 
the 
KMP 
is 
restarted. 
Do 
not 
turn 
the 
KMP 
off 
within 
three 
minutes 
after 
restart. 
Otherwise, 
the 
boot 
upgrade 
will 
fail. 



When 
selecting 
a 
KUKA.AMR 
OS 
deployment 
package, 
KUKA.AMR 
Suite 
automatically 
determines 
the 
version 
of 
the 
package 
based 
on 
its 
name 
and 
selects 
the 
corresponding 
value 
of 
the 
"KUKA.AMR 
OS 
Upgrade 
Version" 
drop-down 
menu. 
Confirm 
that 
the 
value 
indeed 
corresponds 
to 
the 
upgrade 
package. 
Otherwise, 
select 
the 
correct 
value, 
i.e. 
“2.2.0 
and 
earlier” 
or 
“2.3.0 
and 
later”. 


8.2 
Upgrading 
multiple 
KMPs 
KUKA.AMR 
Suite 
can 
be 
used 
to 
deploy 
or 
update 
KUKA.AMR 
OS 
to 
a 
single 
or 
multiple 
KMPs. 
This 
task 
should 
be 
performed 
by 
knowledgeable 
personnel 
only. 


The 
interface 
can 
be 
found 
under 
BaseInfo 
> 
Maintenance 
> 
DeployOS. 



Fig. 
8-3: 
KUKA.AMR 
OS 
deployment 


Upgrading 
without 
KUKA.AMR 
Fleet 


1. 
Switch 
the 
operating 
mode 
of 
the 
KMP 
to 
DebugMode 
or 
Manual-
Mode. 
2. 
Click 
the 
Select 
button 
to 
select 
the 
target 
KUKA.AMR 
OS 
package 
ZIP 
file 
from 
the 
host 
PC. 
3. 
Click 
the 
RefreshState 
button 
and 
check 
whether 
the 
KMP 
can 
be 
upgraded. 
A 
KMP 
cannot 
be 
upgraded 
if 
it 
is 
in 
an 
abnormal 
state, 
132/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 133 -->

KUKA.AMR 
Suite 
2.4 


charging 
or 
with 
a 
low 
battery 
level. 
The 
Deployable 
row 
shows 
True 
if 
the 
KMP 
can 
be 
upgraded 
and 
False 
otherwise. 
The 
upgrade 
can 
be 
forced 
by 
checking 
the 
Allowed 
to 
Force 
Deploy 
checkbox. 


4. 
Inspect 
the 
ROS 
Ids 
(rosid) 
of 
all 
KMPs 
within 
the 
same 
local 
network 
to 
ensure 
that 
they 
are 
different. 
If 
not, 
edit 
the 
KMPs’ 
rosid 
parameters. 
Note 
that 
the 
ROS 
Ids 
must 
be 
in 
the 
range 
0 
-101 
or 
215 
-232 
5. 
Inspect 
the 
AMR 
Type 
parameter 
(AmrType) 
to 
ensure 
that 
it 
is 
the 
same 
as 
indicated 
on 
the 
hardware 
nameplate. 
If 
not, 
check 
the 
Edit 
checkbox 
and 
correct 
the 
KMP 
type 
by 
selecting 
the 
correct 
type 
from 
the 
drop-down 
menu. 
6. 
Check 
the 
KMPs 
to 
be 
upgraded. 
7. 
Click 
OneKeyDeploy. 
The 
upgrade 
process 
starts. 
A 
progress 
bar 
displays 
the 
progress. 
8. 
Once 
the 
upgrade 
process 
is 
finished, 
restart 
each 
KMP 
manually. 
Fig. 
8-4: 
Upgrading 
without 
KUKA.AMR 
Fleet 


Upgrading 
over 
the 
air 
(OTA) 
with 
KUKA.AMR 
Fleet 


Multiple 
KMPs 
can 
be 
upgraded 
while 
in 
the 
AutoMode 
operating 
mode 
using 
KUKA.AMR 
Fleet. 
This 
is 
especially 
useful 
when 
the 
KMPs 
are 
in 
multiple 
locations 
within 
the 
plant. 


Precondition 


• 
The 
KUKA.AMR 
Fleet 
version 
supports 
the 
OTA 
upgrade 
function 
(Version 
1.20 
or 
later). 
• 
The 
target 
KMPs 
are 
not 
assigned 
to 
any 
map 
(its 
status 
is 
Off-site). 
• 
The 
target 
KMPs 
are 
set 
to 
the 
OTA 
mode. 
Deploying 
and 
upgrading 
KUKA.AMR 
OS 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
133/190

<!-- export-segment: 134 -->

KUKA.AMR 
Suite 
2.4 


Deploying 
and 
upgrading 
KUKA.AMR 
OS 



Fig. 
8-5: 
OTA 
status 
management 


Procedure 


1. 
Click 
the 
Select 
button 
to 
select 
the 
deployment 
package. 
2. 
Enter 
the 
KUKA.AMR 
Fleet 
server 
IP 
address, 
username, 
and 
password. 
3. 
Check 
the 
FromFleet 
checkbox. 
4. 
Click 
Scan. 
A 
list 
of 
KMPs 
that 
are 
in 
the 
OTA 
mode 
is 
retrieved. 
KUKA.AMR 
Suite 
verifies 
automatically 
the 
information 
of 
each 
KMP 
in 
the 
list 
and 
determines 
whether 
they 
can 
be 
upgraded. 
KMPs 
that 
pass 
the 
test 
are 
automatically 
selected 
for 
batch 
upgrading. 
5. 
KMPs 
that 
fail 
the 
test 
can 
be 
manually 
edited 
to 
update 
their 
KMP 
model 
and 
ROSID 
information. 
6. 
If 
the 
check 
still 
fails 
for 
a 
KMP, 
it 
can 
be 
forced 
to 
upgrade 
mode 
by 
checking 
the 
Allow 
to 
Force 
Deploy 
checkbox. 
7. 
Click 
the 
OneKeyDeploy 
button 
to 
upgrade 
the 
selected 
KMPs. 
Fig. 
8-6: 
Upgrading 
over 
the 
air 
with 
KUKA.AMR 
Fleet 


The 
specific 
reason 
for 
a 
failed 
check 
can 
be 
viewed 
by 
clicking 
the 
ShowLogs 
button. 
Clicking 
a 
different 
KMP 
on 
the 
deployment 
page 
switches 
the 
displayed 
log 
to 
the 
corresponding 
KMP. 


134/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 135 -->

KUKA.AMR 
Suite 
2.4 


Deploying 
the 
AI 
dependency 
package 


To 
upgrade 
KUKA.AMR 
OS 
from 
V2.3 
to 
V2.4, 
the 
AI 
dependency 
package 
must 
be 
installed 
on 
the 
KMP. 



Not 
applicable 
to 
KMP 
600S, 
KMP 
600WCU. 


Procedure 


1. 
Download 
the 
AI 
dependency 
package 
to 
the 
local 
PC. 
2. 
Switch 
the 
operating 
mode 
of 
the 
KMP 
to 
DebugMode 
or 
Manual-
Mode. 
3. 
Navigate 
to 
BaseInfo 
> 
Maintenance 
> 
DeployOS. 
4. 
Click 
the 
Select 
button 
to 
select 
the 
AI 
dependency 
package 
from 
the 
host 
PC. 
Fig. 
8-7: 
Selecting 
AI 
dependency 
package 


5. 
Select 
KUKA.AMR 
OS 
Upgrade 
Version 
to 
2.3.0 
or 
later 
version. 
6. 
Click 
the 
RefreshState 
button 
in 
the 
KMP 
row, 
to 
check 
whether 
the 
KMP 
can 
be 
upgraded. 
• 
A 
KMP 
cannot 
be 
upgraded 
if 
it 
is 
in 
an 
abnormal 
state, 
charging 
or 
with 
a 
low 
battery 
level. 
• 
The 
Deployable 
row 
shows 
True 
if 
the 
KMP 
can 
be 
upgraded 
and 
False 
otherwise. 
• 
The 
upgrade 
can 
be 
forced 
by 
checking 
the 
Allowed 
to 
Force 
Deploy 
checkbox. 
7. 
Inspect 
the 
ROS 
Ids 
(rosid) 
of 
all 
KMPs 
within 
the 
same 
local 
network 
to 
ensure 
that 
they 
are 
different. 
• 
If 
not, 
edit 
the 
KMPs’ 
rosid 
parameters. 
The 
ROS 
Ids 
must 
be 
in 
the 
range 
0 
-101 
or 
215 
-232. 


8. 
Inspect 
the 
AMR 
Type 
parameter 
(AmrType) 
to 
ensure 
that 
it 
is 
the 
same 
as 
indicated 
on 
the 
hardware 
nameplate. 
• 
If 
not, 
check 
the 
Edit 
checkbox 
and 
correct 
the 
KMP 
type 
by 
selecting 
the 
correct 
type 
from 
the 
drop-down 
menu. 
Deploying 
and 
upgrading 
KUKA.AMR 
OS 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
135/190

<!-- export-segment: 136 -->

KUKA.AMR 
Suite 
2.4 


Deploying 
and 
upgrading 
KUKA.AMR 
OS 



Fig. 
8-8: 
Checking 
the 
AMR 
type 


9. 
Click 
the 
Deploy 
button 
in 
the 
KMP 
row. 
When 
the 
Delete 
File 
dialog 
box 
pops 
up, 
select 
No 
and 
for 
all 
subsequent 
dialog 
boxes 
that 
appear, 
choose 
Yes. 
Fig. 
8-9: 
Delete 
File 
dialog 
box 



Fig. 
8-10: 
Deployment 
confirmation 
dialog 
box 


10. 
Wait 
for 
the 
upgrade 
process 
to 
be 
completed 
successfully. 
11. 
Wait 
for 
the 
automatic 
restart 
or 
manually 
restart 
the 
KMP. 
Fig. 
8-11: 
Deploying 
the 
AI 
dependency 
package 


8.4 
Upgrading 
the 
KMP 
screen 
firmware 
The 
KMP 
screen 
firmware 
can 
be 
upgraded 
in 
KUKA.AMR 
OS 
version 


2.3.1 
and 
later. 
To 
check 
the 
version 
of 
the 
current 
screen 
firmware, 
click 
the 
GetVersion 
button. 
If 
the 
version 
number 
is 
shown 
as 
garbled 
characters, 
it 
indicates 
a 
failed 
upgrade. 
A 
re-upgrade 
is 
required. 


136/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 137 -->

KUKA.AMR 
Suite 
2.4 


DeployingandupgradingKUKA.AMROS
Fig. 
8-12: 
Upgrading 
the 
KMP 
screen 
firmware 


Procedure 


1. 
Select 
the 
KMP. 
2. 
Navigate 
to 
BaseInfo 
> 
Maintenance 
> 
UpgradeScreen. 
3. 
Click 
Select 
to 
select 
the 
package 
from 
the 
local 
PC. 
4. 
(Optional) 
Select 
Upgrade 
the 
font 
library. 
When 
upgrading 
the 
touchscreen, 
the 
font 
library 
is 
not 
upgraded 
by 
default 
to 
reduce 
the 
upgrade 
time. 


5. 
Wait 
for 
the 
upgrade 
to 
be 
completed. 
To 
cancel 
the 
upgrade 
during 
the 
process, 
click 
the 
Cancel 
button. 
6. 
To 
check 
the 
version 
of 
the 
current 
screen 
firmware, 
click 
the 
GetVersion 
button. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
137/190

<!-- export-segment: 138 -->

KUKA.AMR 
Suite 
2.4 


Deploying 
and 
upgrading 
KUKA.AMR 
OS 


138/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 139 -->

KUKA.AMR 
Suite 
2.4 


9 
Business 
and 
navigation 
maps 
management 


9.1 
Editing 
a 
navigation 
map 
The 
map 
editing 
function 
is 
also 
integrated 
in 
the 
page 
App 
> 
RobotCon


trol 
> 
NavMap. 
This 
function 
is 
the 
same 
as 
(>>> 
7.1.7 
"Cleaning 
and 
editing 
a 
map" 
Page 
79). 



Fig. 
9-1: 
Editing 
a 
navigation 
map 


Precondition 


• 
The 
navigation 
map 
(zip 
file) 
has 
been 
downloaded 
to 
the 
PC. 
Procedure 


1. 
Navigate 
to 
App 
> 
RobotControl. 
2. 
Open 
the 
NavMap 
tab. 
3. 
Click 
the 
Open 
button 
to 
open 
the 
local 
navigation 
map 
(zip 
file). 
4. 
Click 
the 
Enable 
Edit 
button 
in 
the 
ToolBar. 
5. 
Use 
the 
tool 
box 
on 
the 
right 
to 
edit 
the 
map. 
6. 
Click 
Save. 
The 
edited 
map 
is 
automatically 
loaded. 
7. 
Click 
the 
Disable 
Edit 
button 
to 
exit 
the 
editing 
mode. 
ToolBox 
Introduction 


ToolDescriptionPentool,usedtofreedrawing.
•Withwhitecontourcolorandappropriatethickness,
thePentoolcanbeusedtoerasenoises.
•Withblackcontourcolorand1-pixelthickness,thePentoolcanbeusedtorepairwalls.
SelectionDrawacircle.
•Withwhitecontourcolorandwhitefillcolor,itcanbeusedtoerasenoises.
Business 
and 
navigation 
maps 
management 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
139/190

<!-- export-segment: 140 -->

KUKA.AMR 
Suite 
2.4 


Business 
and 
navigation 
maps 
management 


Tool 


Description 



Draw 
a 
rectangle. 


• 
With 
white 
contour 
color 
and 
white 
fill 
color, 
it 
can 
be 
used 
to 
erase 
noises. 
Draw 
a 
line. 


• 
With 
black 
contour 
color 
and 
1-pixel 
thickness, 
it 
can 
be 
used 
to 
repair 
walls. 
Eraser. 


• 
Left 
mouse 
button 
press 
to 
erase 
items 
• 
Ctrl 
+ 
mouse 
wheel: 
Zoom 
the 
size 
of 
the 
eraser 
Send 
to 
back. 
Bring 
to 
front. 



Set 
contour 
color 
and 
thickness. 


Set 
fill 
color. 


9.2 
Creating/editing 
a 
business 
map 
Fig. 
9-2: 
Editing 
a 
business 
map 


Procedure 


1. 
Navigate 
to 
App 
> 
RobotControl. 
2. 
Open 
the 
NavMap 
tab. 
3. 
Click 
the 
Open 
button 
to 
open 
the 
local 
navigation 
map 
(zip 
file). 
4. 
(optional) 
Open 
the 
ObstacleAvoidance 
tab 
page 
and 
click 
Open 
to 
open 
a 
local 
obstacle 
avoidance 
strategy 
file. 
140/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 141 -->

KUKA.AMR 
Suite 
2.4 



‒If 
an 
edge 
must 
be 
configured 
with 
a 
special 
obstacle 
avoidance 
strategy, 
then 
an 
obstacle 
avoidance 
strategy 
file 
including 
this 
strategy 
must 
be 
opened. 


‒If 
no 
obstacle 
avoidance 
strategy 
file 
is 
opened, 
then 
the 
strategies 
of 
all 
the 
edges 
are 
set 
to 
default. 


5. 
Open 
the 
BusinessMap 
tab. 
6. 
(optional) 
Click 
the 
Open 
button 
to 
open 
the 
local 
business 
map 
(json) 
that 
needs 
to 
be 
edited. 
7. 
Edit 
BusinessMap 
with 
Edit 
Bar. 
8. 
Save 
BusinessMap 
to 
PC 
after 
editing. 
EditBox 
introduction 


ToolDescriptionSwitchthemousetoselectionmode.
DrawatopographyPointintheBusinessMap.
DrawatopographyPointintheBusinessMapbymarkingapointbytheKMPDrawaunidirectionaledgeDrawabidirectionaledge
9.2.1 
Editing 
operation 
Regular 
editing 
• 
Click 
on 
the 
icon 
in 
the 
Edit 
bar 
and 
add 
a 
point 
on 
the 
map 
by 
clicking 
with 
the 
mouse. 
Fig. 
9-3: 
Adding 
a 
point 
on 
the 
map 


• 
Click 
on 
the 
icon 
in 
the 
Edit 
bar, 
then 
click 
on 
two 
points 
or 
select 
existing 
points 
on 
the 
map 
to 
create 
a 
unidirectional 
edge. 
Business 
and 
navigation 
maps 
management 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
141/190

<!-- export-segment: 142 -->

KUKA.AMR 
Suite 
2.4 


Business 
and 
navigation 
maps 
management 



Fig. 
9-4: 
Selecting 
points 
to 
create 
unidirectional 
edge 


• 
Click 
on 
the 
icon 
in 
the 
Edit 
bar, 
then 
click 
on 
two 
points 
on 
the 
map 
or 
select 
existing 
points 
to 
create 
a 
bidirectional 
edge. 
Fig. 
9-5: 
Selecting 
points 
to 
create 
bidirectional 
edge 


• 
Click 
on 
the 
icon 
in 
the 
Edit 
bar 
to 
switch 
to 
the 
selection 
mode. 
• 
Select 
a 
point 
on 
the 
map, 
right-click, 
and 
configure 
its 
properties 
in 
the 
pop-up 
window. 
‒When 
configuring 
Rack/Bracket 
nodes, 
it 
is 
necessary 
to 
add 
container 
models 
and 
fine 
localization 
models. 


‒Click 
the 
Query 
button 
to 
load 
a 
model 
from 
the 
connected 
KMP. 
‒Click 
the 
ADD 
button 
to 
add 
a 
model 
selected 
from 
the 
combo-
Box 
or 
edit 
the 
input 
box 
manually. 


142/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 143 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
9-6: 
Configuring 
node 
properties 



Fig. 
9-7: 
Query/ADD 
Model 


• 
Select 
a 
point, 
click 
the 
DeleteItem 
button 
to 
delete 
the 
point 
and 
the 
edges 
connecting 
it. 
• 
Select 
an 
edge, 
click 
the 
DeleteItem 
button 
to 
delete 
the 
edge. 
Marking 
a 
point 
by 
the 
KMP 


Precondition 


• 
The 
KMP 
is 
reliably 
localized 
in 
the 
map 
(See 
(>>> 
7.2 
"Localizing 
the 
KMP 
on 
a 
SLAM 
map" 
Page 
88)) 
• 
The 
opened 
map 
in 
NavMap 
is 
the 
same 
as 
the 
active 
KMP 
map. 
Procedure 
1. 
Switch 
to 
the 
BusinessMap 
tab 
and 
click 
the 
icon. 
The 
KMP 
is 
updated 
in 
real-time 
on 
the 
map. 
Business 
and 
navigation 
maps 
management 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
143/190

<!-- export-segment: 144 -->

KUKA.AMR 
Suite 
2.4 


Business 
and 
navigation 
maps 
management 



Fig. 
9-8: 
Real-time 
updated 
KMP 
on 
the 
map 


2. 
Click 
on 
the 
map 
to 
activate 
editing. 
3. 
Press 
Enter 
to 
add 
points. 
Drawing 
a 
curved 
edge 
1. 
Right-click 
on 
an 
existing 
edge. 
Fig. 
9-9: 
Drawing 
a 
curved 
edge 


2. 
Select 
the 
pre-and 
sub-order 
nodes 
and 
click 
Confirm. 
The 
pre-and 
sub-order 
nodes 
determine 
the 
tangential 
edges 
of 
the 
curve. 
144/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 145 -->

KUKA.AMR 
Suite 
2.4 


Businessandnavigationmapsmanagement
Fig. 
9-10: 
Tangential 
edges 
of 
the 
curve 


Configuring 
obstacle 
avoidance 
strategies 


1. 
Open 
the 
ObstacleAvoidance 
tab 
page. 
2. 
Click 
Open 
to 
open 
a 
local 
obstacle 
avoidance 
strategy 
file. 
This 
can 
be 
exported 
from 
KUKA.AMR 
Fleet 
or 
KUKA.AMR 
Suite. 
3. 
Right-click 
on 
an 
edge. 
4. 
Select 
the 
safety 
strategy 
name 
from 
the 
pop-up 
window 
and 
click 
Confirm. 
Fig. 
9-11: 
Selecting 
the 
safety 
strategy 
for 
configuration 


Binding 
a 
business 
map 
to 
a 
navigation 
map 


Description 


The 
term 
“Business 
Map” 
refers 
to 
the 
graph 
(nodes, 
edges, 
stations, 
etc.) 
that 
the 
KMP 
uses 
for 
path 
planning. 
A 
business 
map 
is 
bound 
to 
a 
navigation 
map. 
When 
the 
KMP 
is 
controlled 
through 
the 
VDA5050 
protocol, 
KUKA.AMR 
OS 
requires 
a 
business 
map 
to 
handle 
the 
missions 
assigned 
to 
it 
from 
the 
fleet 
manager. 
In 
this 
case, 
the 
business 
and 
navigation 
maps 
must 
be 
linked 
together 
and 
downloaded 
to 
the 
KMP. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
145/190

<!-- export-segment: 146 -->

Business 
and 
navigation 
maps 
management 


KUKA.AMR 
Suite 
2.4 


The 
business 
and 
navigation 
maps 
management 
page 
can 
be 
found 
under 
App 
> 
RobotControl. 



Fig. 
9-12: 
Business 
and 
navigation 
maps 
management 


Precondition 


• 
A 
navigation 
map 
(zip 
file) 
has 
been 
downloaded 
to 
the 
PC. 
• 
A 
business 
map 
(json 
file) 
and 
obstacle 
avoidance 
strategy 
(json) 
have 
been 
created 
and 
downloaded 
to 
the 
PC. 
Procedure 


1. 
Navigate 
to 
App 
> 
RobotControl. 
2. 
Open 
the 
NavMap 
tab. 
3. 
Click 
the 
Open 
button 
to 
open 
the 
local 
navigation 
map 
(zip 
file). 
4. 
Open 
the 
BusinessMap 
tab. 
5. 
Click 
the 
Open 
button 
to 
open 
the 
local 
business 
map 
(json). 
6. 
Open 
the 
ObstacleAvoidance 
tab. 
7. 
Click 
the 
Open 
button 
to 
open 
the 
local 
obstacle 
avoidance 
strategy 
file 
(json 
file). 
8. 
Open 
the 
MapBind 
tab. 
9. 
Open 
the 
CurMapBind 
tab 
on 
the 
right 
to 
view 
where 
the 
opened 
files 
are 
listed. 
Id 
Description 
ConfigXml 
The 
configuration 
file 
automatically 
created 
when 
the 
navigation 
and 
business 
maps 
are 
linked. 
A 
value 
of 
None 
means 
the 
two 
maps 
are 
not 
linked. 
BusinessMap 
The 
business 
map 
information 
ObstacleAvoid 
The 
obstacle 
avoidance 
strategy 
file 
information 
SLAMMap 
Refer 
to 
(>>> 
7.8 
"Navigation 
SLAMMapData 
map" 
Page 
128). 
SLAMMapRawData 
FeatureMap 
QRNavMap 
TextureMap 
Not 
supported. 


146/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 147 -->

KUKA.AMR 
Suite 
2.4 


Id 


Description 


NavAreaMap 


Not 
supported. 



Fig. 
9-13: 
Opened 
files 


10. 
Click 
the 
Bind 
button 
to 
link 
the 
two 
files. 
A 
link 
configuration 
file 
is 
created 
automatically. 
These 
files 
are 
packaged 
into 
a 
zip 
file 
that 
is 
saved 
under 
the 
user-selected 
folder 
and 
is 
named 
“[Business 
Map 
Name]#[Obstacle 
Avoidance 
Strategy 
File 
Name]#[Navigation 
Map 
Name]#[Timestamp]”.zip. 
Fig. 
9-14: 
Output 
zip 
file 


11. 
Click 
the 
Open 
button 
to 
open 
the 
zip 
file 
that 
was 
just 
generated. 
Querying 
linked 
maps 
in 
the 
KMP 


Procedure 


1. 
Select 
the 
KMP. 
2. 
Navigate 
to 
App 
> 
RobotControl 
>RobotControl 
> 
MapBind. 
3. 
Click 
the 
Query 
button 
to 
query 
the 
linked 
maps 
in 
the 
KMP. 
• 
The 
query 
results 
in 
the 
pop-up 
window 
show 
the 
activated 
navigation 
map, 
business 
map 
and 
obstacle 
avoidance 
strategy. 
• 
All 
the 
linked 
maps 
are 
listed 
in 
the 
AmrMapBindList 
tab 
page. 
• 
The 
activated 
maps 
are 
highlighted 
in 
the 
AmrMapBindList 
tab 
page. 
Business 
and 
navigation 
maps 
management 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
147/190

<!-- export-segment: 148 -->

Business 
and 
navigation 
maps 
management 


KUKA.AMR 
Suite 
2.4 


• 
If 
any 
map 
file 
name 
is 
shown 
as 
red, 
that 
means 
the 
map 
file 
has 
been 
deleted 
in 
the 
KMP. 
• 
If 
any 
map 
md5 
is 
shown 
as 
red, 
that 
means 
the 
map 
has 
been 
changed 
in 
the 
KMP. 
• 
In 
any 
case, 
the 
linked 
maps 
group 
is 
invalid, 
it 
should 
be 
deleted. 
Fig.9-15:LinkedmapsintheKMP


Fig. 
9-16: 
Invalid 
linked 
maps 
group 


9.5 
Loading 
linked 
maps 
to 
the 
KMP 
Description 


The 
term 
“Business 
Map” 
refers 
to 
the 
graph 
(nodes, 
edges, 
stations, 
etc.) 
that 
the 
KMP 
uses 
for 
path 
planning. 
A 
business 
map 
is 
bound 
to 
a 
navigation 
map. 
When 
the 
KMP 
is 
controlled 
through 
the 
VDA5050 
protocol, 
KUKA.AMR 
OS 
requires 
a 
business 
map 
to 
handle 
the 
missions 
assigned 
to 
it 
from 
the 
fleet 
manager. 
In 
this 
case, 
the 
business 
and 
navigation 
maps 
must 
be 
linked 
together 
and 
downloaded 
to 
the 
KMP. 


The 
business 
and 
navigation 
maps 
management 
page 
can 
be 
found 
under 
App 
> 
RobotControl. 


148/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 149 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
9-17: 
Business 
and 
navigation 
maps 
management 


Precondition 


• 
A 
business 
and 
navigation 
maps 
have 
been 
linked. 
Procedure 


1. 
Navigate 
to 
App 
> 
RobotControl 
> 
RobotControl 
> 
MapBind. 
2. 
Click 
the 
Open 
button 
to 
open 
the 
zip 
file 
that 
was 
generated 
after 
binding 
the 
business 
and 
navigation 
maps. 
3. 
Select 
the 
KMP. 
4. 
Click 
the 
Upload 
to 
AMR 
button 
to 
upload 
the 
linked 
files 
to 
the 
KMP. 
Fig. 
9-18: 
Loading 
linked 
maps 
to 
the 
KMP 


5. 
Click 
Query 
to 
query 
the 
linked 
files 
information 
in 
the 
KMP. 
The 
query 
result 
is 
shown 
in 
AmrMapBindList 
tab 
page. 
Business 
and 
navigation 
maps 
management 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
149/190

<!-- export-segment: 150 -->

KUKA.AMR 
Suite 
2.4 


Business 
and 
navigation 
maps 
management 



Fig. 
9-19: 
Bound 
maps 
list 


9.6 
Downloading 
linked 
maps 
to 
the 
PC 
Description 


The 
term 
“Business 
Map” 
refers 
to 
the 
graph 
(nodes, 
edges, 
stations, 
etc.) 
that 
the 
AMR 
uses 
for 
path 
planning. 
A 
business 
map 
is 
bound 
to 
a 
navigation 
map. 
When 
the 
AMR 
is 
controlled 
through 
the 
VDA5050 
protocol, 
KUKA.AMR 
OS 
requires 
a 
business 
map 
to 
handle 
the 
missions 
assigned 
to 
it 
from 
the 
fleet 
manager. 
In 
this 
case, 
the 
business 
and 
navigation 
maps 
must 
be 
linked 
together 
and 
downloaded 
to 
the 
AMR. 


The 
business 
and 
navigation 
maps 
management 
page 
can 
be 
found 
under 
App 
> 
RobotControl. 



Fig. 
9-20: 
Business 
and 
navigation 
maps 
management 


Procedure 


1. 
Navigate 
to 
App 
> 
RobotControl 
> 
RobotControl 
> 
MapBind. 
150/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 151 -->

KUKA.AMR 
Suite 
2.4 


2. 
Select 
the 
AMR. 
3. 
Click 
the 
Query 
button. 
A 
list 
of 
linked 
maps 
is 
displayed 
the 
AmrMap-
BindList 
tab. 
4. 
Select 
the 
desired 
file. 
5. 
Click 
the 
Download 
button. 
6. 
Click 
Yes 
to 
confirm 
the 
information 
in 
the 
pop-up 
window. 
Fig.9-21:Downloadinginformation


Fig. 
9-22: 
Downloading 
status 


7. 
Click 
the 
Open 
button 
to 
open 
the 
zip 
file 
that 
was 
just 
downloaded. 
Setting 
the 
KMP 
on 
linked 
maps 


Description 


The 
term 
“Business 
Map” 
refers 
to 
the 
graph 
(nodes, 
edges, 
stations, 
etc.) 
that 
the 
KMP 
uses 
for 
path 
planning. 
A 
business 
map 
is 
bound 
to 
a 
navigation 
map. 
When 
the 
KMP 
is 
controlled 
through 
the 
VDA5050 
protocol, 
KUKA.AMR 
OS 
requires 
a 
business 
map 
to 
handle 
the 
missions 
assigned 
to 
it 
from 
the 
fleet 
manager. 
In 
this 
case, 
the 
business 
and 
navigation 
maps 
must 
be 
linked 
together 
and 
downloaded 
to 
the 
KMP. 


The 
business 
and 
navigation 
maps 
management 
page 
can 
be 
found 
under 
App 
> 
RobotControl. 


Business 
and 
navigation 
maps 
management 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
151/190

<!-- export-segment: 152 -->

KUKA.AMR 
Suite 
2.4 


Business 
and 
navigation 
maps 
management 



Fig. 
9-23: 
Business 
and 
navigation 
maps 
management 


Precondition 


• 
Linked 
maps 
are 
already 
loaded 
to 
the 
KMP. 
• 
The 
KMP 
is 
in 
DebugMode. 
Procedure 


1. 
Navigate 
to 
App 
> 
RobotControl 
> 
RobotControl 
> 
MapBind. 
2. 
Click 
the 
Query 
button 
to 
query 
the 
linked 
maps 
in 
the 
KMP. 
3. 
Open 
the 
AmrMapBindList 
tab, 
and 
right-click 
the 
desired 
ConfigXML 
entry. 
4. 
Click 
the 
Switch 
button. 
Fig. 
9-24: 
Switch 
button 


152/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 153 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
9-25: 
Switch 
confirmation 


Deleting 
linked 
maps 
in 
the 
KMP 


Procedure 


1. 
Select 
the 
KMP. 
2. 
Navigate 
to 
App 
> 
RobotControl 
>RobotControl 
> 
MapBind. 
3. 
Click 
the 
Query 
button 
to 
query 
the 
linked 
maps 
in 
the 
KMP. 
4. 
Open 
AmrMapBindList 
tab 
page 
and 
right-click 
on 
one 
ConfigXml. 
5. 
Click 
the 
Delete 
button 
in 
the 
right-click 
menu. 
• 
The 
linked 
business 
map 
will 
be 
deleted. 
• 
The 
linked 
obstacle 
avoidance 
strategy 
file 
will 
be 
deleted. 
• 
The 
linked 
navigation 
maps 
will 
not 
be 
deleted, 
they 
can 
be 
deleted 
through 
the 
navigation 
map 
management 
page. 
• 
The 
activated 
linked 
maps 
cannot 
be 
deleted. 
• 
If 
the 
linked 
obstacle 
avoidance 
strategy 
file 
is 
also 
linked 
with 
other 
business 
maps, 
then 
it 
will 
not 
be 
deleted. 
Fig. 
9-26: 
Deleting 
one 
linked 
maps 
group 


Business 
and 
navigation 
maps 
management 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
153/190

<!-- export-segment: 154 -->

KUKA.AMR 
Suite 
2.4 


Business 
and 
navigation 
maps 
management 



Fig. 
9-27: 
The 
activated 
linked 
maps 
cannot 
be 
deleted 


154/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 155 -->

KUKA.AMR 
Suite 
2.4 


10 
Robot 
control 
system 


10.1 
Limitations/Preconditions 
KUKA.AMR 
Suite 
can 
be 
used 
to 
schedule 
missions 
to 
a 
KMP 
that 
is 
configured 
to 
use 
the 
VDA5050 
protocol. 
Refer 
to 
(>>> 
5.4 
"Fleet 
manager 
configuration" 
Page 
36). 


The 
interface 
can 
be 
found 
under 
App> 
RobotControl 
> 
AMR. 


• 
This 
function 
is 
available 
only 
in 
KUKA.AMR 
OS 
2.3.x 
or 
later. 
• 
The 
KMP 
must 
be 
configured 
to 
use 
the 
VDA5050 
protocol. 
• 
The 
KMP 
must 
be 
switched 
to 
linked 
navigation 
and 
business 
maps. 
• 
Only 
a 
single 
KMP 
can 
be 
commanded 
at 
a 
time. 
• 
The 
KMP 
must 
be 
in 
AutoMode. 
• 
The 
KMP 
location 
must 
be 
RELIABLE. 
Fig. 
10-1: 
Mission 
scheduling 


10.2 
Activating/Deactivating 
scheduling 
from 
KUKA.AMR 
Suite 
KUKA.AMR 
Suite 
can 
be 
used 
to 
schedule 
missions 
to 
a 
KMP 
that 
is 
configured 
to 
use 
the 
VDA5050 
protocol. 
Refer 
to 
(>>> 
5.4 
"Fleet 
manager 
configuration" 
Page 
36). 


The 
interface 
can 
be 
found 
under 
App 
> 
RobotControl 
> 
AMR. 


Procedure 


1. 
Select 
the 
KMP. 
2. 
Navigate 
to 
App 
> 
RobotControl 
> 
RobotControl 
> 
MapBind. 
3. 
Click 
the 
Open 
button 
to 
open 
the 
linked 
navigation 
and 
business 
map. 
4. 
Navigate 
to 
App 
> 
RobotControl 
> 
RobotControl 
> 
AMR. 
5. 
Click 
the 
Activate 
KS 
Scheduling 
button 
to 
activate 
scheduling 
missions 
from 
KUKA.AMR 
Suite. 
The 
button 
text 
becomes 
Deactivate 
KS 
Scheduling. 
6. 
Click 
the 
Entry 
button. 
7. 
To 
deactivate 
scheduling, 
click 
Deactivate 
KS 
Scheduling. 
Ensure 
that 
the 
KMP 
is 
not 
busy 
before 
deactivating 
scheduling. 
Robot 
control 
system 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
155/190

<!-- export-segment: 156 -->

KUKA.AMR 
Suite 
2.4 


Robot 
control 
system 



Fig. 
10-2: 
Activating 
Scheduling 



Fig. 
10-3: 
Loading 
SLAMMap 



Fig. 
10-4: 
Loading 
Business 
Map 


156/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 157 -->

KUKA.AMR 
Suite 
2.4 


Robotcontrolsystem
Fig. 
10-5: 
Loaded 
map 


10.3 
Entering 
a 
container 
KUKA.AMR 
Suite 
can 
be 
used 
to 
schedule 
missions 
to 
a 
KMP 
that 
is 
configured 
to 
use 
the 
VDA5050 
protocol. 
Refer 
to 
(>>> 
5.4 
"Fleet 
manager 
configuration" 
Page 
36). 


The 
interface 
can 
be 
found 
under 
App> 
RobotControl 
> 
AMR. 


Procedure 


1. 
Click 
the 
ContainerSetting 
tab. 
2. 
Create 
a 
new 
container. 
• 
Enter 
the 
container 
Id 
in 
the 
“ID” 
text 
field. 
If 
the 
container 
is 
identified 
by 
a 
QR 
code, 
enter 
the 
QR 
Code 
ID, 
e.g. 
“ID:ABC105”.; 
If 
no 
QR 
code 
is 
affixed 
to 
the 
container, 
use 
any 
unique 
ID. 
• 
Enter 
the 
container 
model 
in 
the 
Model 
text 
field 
(without 
the 
.xml 
extension). 
• 
Click 
New. 
The 
container 
is 
created. 
• 
Click 
Query. 
The 
newly 
created 
container 
is 
displayed. 
3. 
Click 
the 
desired 
Rack 
Node 
on 
the 
graph, 
the 
node 
info 
will 
be 
filled 
in 
the 
Shelf 
Entry 
Point 
text 
field. 
4. 
Click 
Entry 
to 
assign 
the 
container 
to 
the 
Rack 
Node. 
Fig. 
10-6: 
Container 
setting 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
157/190

<!-- export-segment: 158 -->

KUKA.AMR 
Suite 
2.4 


Robot 
control 
system

10.4 
Scheduling 
a 
single 
mission 
KUKA.AMR 
Suite 
can 
be 
used 
to 
schedule 
missions 
to 
a 
KMP 
that 
is 
configured 
to 
use 
the 
VDA5050 
protocol. 
Refer 
to 
(>>> 
5.4 
"Fleet 
manager 
configuration" 
Page 
36). 


The 
interface 
can 
be 
found 
under 
App> 
RobotControl 
> 
AMR. 


Scheduling 
a 
move 
task 


1. 
Click 
the 
Move 
tab 
page. 
Fig. 
10-7: 
Move 
task 
setting 


2. 
Click 
the 
target 
node 
on 
the 
graph. 
3. 
Edit 
the 
container 
settings. 
These 
settings 
are 
only 
available 
for 
KUKA.AMR 
OS 
2.3.2 
or 
later. 
• 
Is 
Container: 
Whether 
the 
target 
node 
is 
a 
“Rack 
Node” 
and 
there 
is 
a 
container 
at 
that 
node. 
• 
Is 
QRCode: 
Whether 
the 
container 
at 
the 
target 
node 
has 
a 
rack 
QR 
Code. 
• 
ContainerID: 
The 
ID 
of 
the 
container 
at 
the 
target 
node. 
4. 
Click 
Execute 
to 
schedule 
the 
Move 
task. 
Scheduling 
a 
transport 
task 


1. 
Click 
the 
Carry 
tab. 
Fig. 
10-8: 
Transport 
task 
setting 


158/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 159 -->

KUKA.AMR 
Suite 
2.4 


2. 
Enter 
the 
container 
Id 
in 
the 
Container 
ID 
text 
field. 
Refer 
to 
(>>> 
10.3 
"Entering 
a 
container" 
Page 
157). 
3. 
Use 
the 
IsQRCode 
drop-down 
list 
to 
specify 
whether 
the 
container 
is 
equipped 
with 
a 
QR 
code. 
If 
so, 
the 
KMP 
will 
try 
to 
detect 
the 
QR 
Code, 
and 
adjust 
its 
pose 
to 
be 
at 
its 
center. 
It 
will 
then 
raise 
its 
lift 
to 
carry 
the 
container. 
4. 
Enter 
the 
location 
of 
the 
container 
(node 
Id) 
in 
the 
Shelf 
Node 
text 
field. 
5. 
Click 
the 
target 
Rack 
node 
on 
the 
graph. 
6. 
Click 
Execute 
to 
assign 
the 
transport 
task. 
Scheduling 
a 
lift-up 
task 


1. 
Click 
the 
Up/Down 
tab. 
Fig. 
10-9: 
Lift 
task 
setting 


2. 
Enter 
the 
container 
Id 
in 
the 
Container 
ID 
text 
field. 
Refer 
to 
(>>> 
10.3 
"Entering 
a 
container" 
Page 
157). 
3. 
Use 
the 
IsQRCode 
drop-down 
list 
to 
specify 
whether 
the 
container 
is 
equipped 
with 
a 
QR 
code. 
If 
so, 
the 
KMP 
will 
try 
to 
detect 
the 
QR 
code, 
and 
adjust 
its 
pose 
to 
be 
at 
its 
center. 
It 
will 
then 
raise 
its 
lift 
to 
carry 
the 
container. 
4. 
Enter 
the 
location 
of 
the 
container 
(node 
Id) 
in 
the 
Shelf 
Node 
text 
field. 
NOTICE
‒For 
KUKA.AMR 
OS 
2.3.2 
or 
later, 
if 
the 
KMP 
is 
currently 
not 
at 
the 
“Shelf 
Node”, 
it 
will 
automatically 
move 
to 
the 
node, 
and 
lift 
the 
container. 


‒For 
KUKA.AMR 
OS 
earlier 
than 
2.3.2, 
the 
user 
must 
make 
sure 
that 
the 
KMP 
is 
at 
the 
“Shelf 
Node”. 


5. 
Click 
the 
LiftUp 
button. 
Scheduling 
a 
lift-down 
task 


1. 
Click 
the 
Up/Down 
tab. 
Robot 
control 
system 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
159/190

<!-- export-segment: 160 -->

Robot 
control 
system 


KUKA.AMR 
Suite 
2.4 


2. 
Enter 
the 
container 
Id 
in 
the 
Container 
ID 
text 
field. 
Refer 
to 
(>>> 
10.3 
"Entering 
a 
container" 
Page 
157). 
3. 
Use 
the 
IsQRCode 
drop-down 
list 
to 
specify 
whether 
the 
container 
is 
equipped 
with 
a 
QR 
code. 
NOTICE
This 
functionality 
is 
available 
only 
KUKA.AMR 
OS 
2.3.2 
or 
later. 


4. 
Enter 
the 
location 
of 
the 
KMP/container 
(node 
Id) 
in 
the 
Shelf 
Node 
text 
field. 
5. 
Click 
the 
PutDown 
button. 
Scheduling 
a 
charge 
task 


1. 
Click 
the 
Charge 
button. 
The 
KMP 
automatically 
moves 
to 
an 
available 
and 
compatible 
Charging 
Node 
and 
starts 
charging. 
2. 
To 
stop 
charging, 
click 
the 
ExitCharge 
button. 
The 
KMP 
stops 
charging 
and 
leaves 
the 
charging 
node. 
Fig. 
10-10: 
ExitCharge 
button 


Canceling 
tasks 


To 
cancel 
a 
task, 
select 
Cancel 
from 
the 
drop-down 
list 
and 
click 
Task-
Command. 
Any 
task 
that 
has 
been 
scheduled 
is 
canceled 
and 
the 
KMP 
enters 
the 
Idle 
state. 



Fig. 
10-11: 
Cancel 
command 


10.5 
Executing 
command 
scripts 
KUKA.AMR 
Suite 
can 
be 
used 
to 
schedule 
missions 
to 
a 
KMP 
that 
is 
configured 
to 
use 
the 
VDA5050 
protocol. 
Refer 
to 
(>>> 
5.4 
"Fleet 
manager 
configuration" 
Page 
36). 


The 
interface 
can 
be 
found 
under 
App> 
RobotControl 
> 
AMR. 


KUKA.AMR 
Suite 
provides 
the 
possibility 
to 
program 
and 
execute 
a 
set 
of 
commands. 
These 
include 
motion, 
lift 
actions 
and 
charging. 
Furthermore, 
a 
charging 
strategy 
can 
be 
implemented 
so 
that 
the 
KMP 
can 
automatically 
travel 
to 
a 
charging 
station 
and 
start 
charging 
when 
its 
battery 
level 
is 
below 
a 
specified 
value. 


Configuring 
an 
automatic 
charging 
strategy 


1. 
Click 
the 
AutoMoveScript 
tab. 
2. 
Enter 
the 
Force 
Charge 
Level. 
If 
the 
battery 
level 
is 
less 
than 
this 
percentage, 
the 
KMP 
will 
travel 
to 
a 
charging 
station 
and 
cannot 
be 
interrupted 
until 
reaching 
the 
Target 
battery 
level. 
3. 
Enter 
the 
Target 
Battery 
Level. 
160/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 161 -->

KUKA.AMR 
Suite 
2.4 


4. 
Click 
the 
Turn 
On 
Auto 
Charge 
button. 
5. 
To 
turn 
off 
the 
auto 
charging 
strategy, 
click 
the 
Turn 
Off 
Auto 
Charge 
button. 
Fig. 
10-12: 
Automatic 
charging 
configuration 


Executing 
a 
move 
script 


1. 
Click 
the 
AutoMoveScript 
tab. 
2. 
Type 
the 
script 
in 
the 
scripting 
area 
(An 
example 
script 
with 
description 
is 
shown 
in 
the 
interface). 
3. 
Click 
the 
Examine 
Script 
button 
to 
check 
the 
input 
script. 
4. 
Click 
the 
Execute 
button. 
Robot 
control 
system 


Fig. 
10-13: 
Example 
script 
with 
description 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
161/190

<!-- export-segment: 162 -->

KUKA.AMR 
Suite 
2.4 


Robot 
control 
system 



Fig. 
10-14: 
Examine 
script 



Fig. 
10-15: 
Executing 
a 
Move 
script 


Terminating 
a 
script 
execution 


1. 
Click 
the 
AutoMoveScript 
tab. 
2. 
Click 
the 
Stop 
button. 
3. 
Select 
Cancel 
and 
click 
TaskCommand 
to 
cancel 
the 
script 
executions. 
Viewing 
the 
KMP 
status 


The 
KMP 
status 
is 
displayed 
in 
the 
RobotStatus 
tab. 
The 
status 
includes 
the 
task 
status, 
the 
KUKA.AMR 
OS 
application 
module 
status, 
the 
current 
errors, 
and 
the 
error 
history. 


162/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 163 -->

KUKA.AMR 
Suite 
2.4 



Fig. 
10-16: 
KMP 
status 


Syntax 


NOTICE
• 
Script 
is 
case 
sensitive. 
• 
Spaces 
must 
be 
used 
to 
separate 
parameters. 
• 
Spaces 
at 
the 
beginning 
and/or 
end 
of 
a 
line 
are 
ignored. 
Loop 
command 


The 
loop…endloop 
Loop 
is 
used 
to 
repeat 
the 
inner 
part 
of 
the 
code 
for 
the 
specified 
number 
of 
cycles. 
Syntax 
of 
loop…endloop 
Loop: 


loopnumberofcycles#bodyofloopendloop
Move 
command 


The 
move 
command 
is 
used 
to 
schedule 
a 
move 
task. 


Syntax: 


Move[TargetNode][IsContainer][ContainerID][IsQRCode]
Robot 
control 
system 


Example: 


Move 
12 
0 
AA11 
0 


Carry 
command 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
163/190

<!-- export-segment: 164 -->

KUKA.AMR 
Suite 
2.4 


Robot 
control 
system

The 
carry 
command 
is 
used 
to 
schedule 
a 
transport 
task. 


Syntax: 


Carry 
[Container 
ID] 
[Is 
QRCode] 
[Shelf 
Node] 
[Target 
Node] 


Example: 


Carry 
AA11 
0 
23 
26 


Lift-up 
command 


The 
LiftUp 
command 
is 
used 
to 
schedule 
a 
lift 
up 
task. 


Syntax: 


LiftUp 
[Container 
ID] 
[Is 
QRCode] 
[Shelf 
Node] 


Example: 


LiftUp 
AA11 
0 
23 


Put-down 
command 


The 
PutDown 
command 
is 
used 
to 
schedule 
a 
lift 
down 
task. 


Syntax: 


PutDown[ContainerID][IsQRCode][ShelfNode]
Example: 


PutDown 
AA11 
0 
23 


Charge 
command 


The 
Charge 
command 
is 
used 
to 
schedule 
a 
charge 
task. 


Syntax: 


Charge 
[Target 
Battery 
Level] 


Example: 


Charge 
60 


Exit-charge 
command 


The 
ExitCharge 
command 
is 
used 
to 
stop 
charging. 


Syntax: 


ExitCharge 


Wait 
command 


The 
wait 
command 
is 
used 
to 
wait 
for 
the 
last 
task 
done. 


Syntax: 


wait 
0 


Sleep 
command 


The 
sleep 
command 
is 
used 
to 
put 
KMP 
to 
sleep 
for 
a 
period 
of 
time 
during 
which 
KUKA.AMR 
Suite 
will 
not 
assign 
any 
new 
task 
to 
the 
KMP. 


Syntax: 


sleep 
[time(unit:ms)] 


Example: 


164/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 165 -->

KUKA.AMR 
Suite 
2.4 


sleep 
60000 


Comments 


A 
hash 
mark 
(#) 
at 
the 
beginning 
of 
a 
line 
indicates 
that 
the 
line 
is 
a 
comment. 


Example 


loop 
10 


#A 
Move 
Task. 
Note: 
Parameters 
for 
Move 
Task: 
params[0]:"Target 
Node";
params[1]:"Is 
Container";params[2]:"ContainerID";params[3]:"Is 
QRCode" 
Move 
12 
0 
AA11 
0 
#wait 
the 
last 
task 
done 
wait 
0 
#A 
Carry 
Task 
#Note: 
Parameters 
for 
Carry 
Task: 
params[0]:"Container 
ID";
params[1]:"Is 
QRCode"; 
params[2]:"Shelf 
Node";
params[3]:"Target 
Node" 
Carry 
AA11 
0 
23 
26 
#wait 
the 
last 
task 
done 
wait 
0 
#A 
Tray 
Rotate 
Task 
#Note: 
only 
available 
for 
KUKA.AMR 
OS 
>= 
2.3.2.x 
#Note: 
Parameters 
for 
Tray 
Rotate 
Task: 
params[0]:"TargetDegree" (unit:degree, 
in 
world 
frame)
TrayRotate 
90 
#wait 
the 
last 
task 
done 
wait 
0 
#A 
Lift 
Up 
Task 
#Note: 
Parameters 
for 
Lift 
Up 
Task: 
params[0]:"ContainerID"; 
params[1]:"IsQRCode"; 
params[2]:"Shelf 
Node" 
LiftUp 
AA11 
0 
23 
#wait 
the 
last 
task 
done 
wait 
0 
#A 
Put 
Down 
Task 
#Note: 
Parameters 
for 
Put 
Down 
Task: 
params[0]:"ContainerID"; 
params[1]:"IsQRCode"; 
params[2]:"Shelf 
Node" 
PutDown 
AA11 
0 
23 
#wait 
the 
last 
task 
done 
wait 
0 
#A 
Charge 
Task 
#Note: 
Parameters 
for 
Charge 
Task: 
params[0]:"TargetBattery 
Level" 
Charge 
60 
#wait 
the 
last 
task 
done 
wait 
0 


Robot 
control 
system 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
165/190

<!-- export-segment: 166 -->

Robot 
control 
system 


KUKA.AMR 
Suite 
2.4 


#sleep 
some 
time, 
unit:ms 
sleep 
60000 


#A 
Exit 
Charge 
Task 
ExitCharge 


#wait 
the 
last 
task 
done 


wait 
0 


endloop 


166/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 167 -->

KUKA.AMR 
Suite 
2.4 


11 
Troubleshooting 


11.1 
Online 
diagnosis 
11.1.1 
Controller 
status 
Fig. 
11-1: 
Controller 
status 


The 
status 
of 
the 
KUKA.AMR 
OS 
control 
module 
is 
displayed 
under 
Controller 
> 
Status. 


Item 
Description 
Notes 
Operation 
Mode 
The 
current 
operating 
mode 
of 
the 
KMP. 
Motor 
Status 
• 
Enabled: 
The 
motor 
is 
enabled 
• 
Disabled: 
The 
motor 
is 
disabled 
Gyro 
Zero 
• 
True: 
The 
gyro 
is 
calibrated 
• 
False: 
The 
gyro 
is 
not 
calibrated 
Lift 
Calibration 
• 
Calibrated: 
The 
lift 
is 
calibrated 
• 
Error: 
The 
lift 
is 
not 
calibrated 
Lift 
Status 
• 
Up: 
The 
lift 
is 
up 
• 
Down: 
The 
lift 
is 
down 
Lift 
Height 
Displays 
the 
current 
lift 
height 
Lift 
Angle 
The 
angle 
of 
the 
lift 
relative 
to 
the 
KMP 
chassis. 
Only 
applies 
to 
KMPs 
whose 
lift 
can 
rotate 
relative 
to 
the 
KMP 
chassis. 
For 
others, 
the 
lift 
angle 
is 
always 
zero. 
Is 
EStopped 
• 
True: 
An 
Estop 
button 
is 
pressed 
• 
False: 
No 
Estop 
button 
is 
pressed 


Troubleshooting 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
167/190

<!-- export-segment: 168 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting 


Item 
Description 
Notes 
Bumper 
Triggered 
• 
True: 
The 
collision 
bumper 
is 
triggered. 
• 
False: 
The 
collision 
bumper 
is 
not 
triggered. 
Is 
Charging 
• 
True: 
The 
KMP 
is 
charging. 
• 
False: 
The 
KMP 
is 
not 
charging. 
Battery 
Level 
The 
battery 
power 
level 
(%) 
Refer 
to 
(>>> 
5.6 
"Power 
management" 
Page 
41) 
for 
more 
information.
In 
SleepMode 
• 
True: 
The 
KMP 
is 
in 
sleep 
mode. 
• 
False: 
The 
KMP 
is 
not 
in 
sleep 
mode. 
Angular 
Speed 
The 
current 
angular 
speed 
of 
the 
KMP. 
Linear 
Speed 
The 
current 
linear 
speed 
of 
the 
KMP. 
Position 
The 
position 
of 
the 
KMP 
in 
the 
map 
coordinate 
system; 
in 
the 
format 
“X:m,Y:m,Theta:
deg”. 
Loc.confid. 
Reliability 
of 
the 
location 
of 
the 
KMP: 
• 
0 
– 
50: 
Location 
is 
not 
reliable 
• 
51 
– 
100: 
Location 
is 
reliable 
Localized 
• 
1: 
The 
KMP 
is 
localized 
• 
0: 
The 
KMP 
is 
not 
localized 
Current 
Cmd 
The 
command 
that 
the 
KUKA.AMR 
OS 
control 
module 
is 
executing 
or 
has 
finished 
executing. 
The 
commond 
type 
has 
the 
format: 
"TypeID:
Description”, 
e.g. 
“5: 
Tray_LIFTDown”. 


168/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 169 -->

KUKA.AMR 
Suite 
2.4 


Item 
Description 
Notes 
Cmd 
Status 
The 
status 
of 
the 
KUKA.AMR 
OS 
control 
module 
is 
executing 
or 
has 
finished 
executing: 
• 
Done: 
The 
command 
is 
completed 
successfully. 
• 
In 
Execution: 
The 
command 
is 
still 
being 
executed. 
• 
Error: 
The 
command 
execution 
was 
not 
successful. 
If 
the 
status 
is 
“Error”, 
check 
the 
error 
codes 
reported 
by 
the 
KUKA.AMR 
OS 
control 
module 
and 
refer 
to 
(>>> 
11.1.2 
"KUKA.AM 
R 
OS 
control 
module 
message 
codes" 
Page 
169) 
for 
details. 
Current 
PathId 
The 
ID 
of 
the 
task 
the 
KMP 
is 
currently 
executing. 
Path 
Status 
• 
Done: 
The 
KMP 
has 
completed 
the 
task. 
• 
In 
Execution: 
The 
KMP 
is 
currently 
executing 
the 
task. 
• 
Error: 
The 
KMP 
has 
encountered 
errors 
and 
is 
stopped. 
If 
the 
status 
is 
“Error”, 
check 
the 
error 
codes 
reported 
by 
the 
KUKA.AMR 
OS 
control 
module 
and 
refer 
to 
(>>> 
11.1.2 
"KUKA.AM 
R 
OS 
control 
module 
message 
codes" 
Page 
169) 
for 
details. 


If 
any 
heading 
is 
highlighted 
in 
red, 
a 
hardware 
initialization 
is 
required 
to 
restore 
the 
KMP 
to 
its 
normal 
state. 
Refer 
to 
(>>> 
6.2 
"Commonly 
used 
commands" 
Page 
62). 


11.1.2 
KUKA.AMR 
OS 
control 
module 
message 
codes 
The 
message 
codes 
reported 
by 
the 
KUKA.AMR 
OS 
control 
module 
can 
be 
found 
under 
Controller 
> 
Status 
> 
Current 
Controller 
Errors. 



Fig. 
11-2: 
Current 
controller 
errors 


NOTICE
Troubleshooting 


• 
The 
messages 
follow 
the 
format: 
“time-level-Code-Cause-Remedy”. 
• 
For 
error 
codes 
not 
described 
in 
this 
table, 
take 
a 
log 
and 
contact 
KUKA 
support. 
• 
Messages 
with 
a 
“WARN” 
level 
can 
be 
ignored. 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
169/190

<!-- export-segment: 170 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting 


Controller 
Message 
Code 
Level 
Description/Cause 
Remedy 
0x202 
Fatal 
Error 
Front 
bumper 
is 
triggered 
Move 
the 
KMP 
away 
from 
the 
obstacle 
and 
make 
sure 
the 
bumper 
is 
no 
longer 
triggered. 
Then 
press 
the 
hardware 
reset 
button 
for 
five 
seconds. 
0x203 
Fatal 
Error 
Rear 
bumper 
is 
triggered 
0x204 
Fatal 
Error 
Estop 
button 
is 
pressed 
Release 
the 
Estop 
button 
and 
press 
the 
hardware 
reset 
button 
for 
five 
seconds. 
0x206 
Error 
FNx 
error 
Make 
sure 
the 
FNA 
has 
been 
set 
up. 
0x207 
Error 
Safety 
PLC 
controller 
error. 
There 
may 
be 
obstacles 
in 
the 
Protective 
Field. 
Make 
sure 
there 
are 
no 
obstacles 
in 
the 
Protective 
Field. 
0x305 
Warning 
Battery 
power 
level 
is 
lower 
than 
20%. 
Charge 
the 
KMP. 
0x307 
Fatal 
Error 
Battery 
power 
level 
is 
lower 
than 
10%. 
Charge 
the 
KMP 
and 
press 
the 
hardware 
reset 
button 
for 
five 
seconds 
when 
the 
battery 
level 
is 
higher 
than 
15%. 
0x605 
Error 
Location 
of 
the 
KMP 
is 
not 
initialized. 
Check 
the 
location 
of 
the 
KMP. 
Use 
KUKA.AMR 
Suite 
to 
initialize 
the 
AMR’s 
location. 
0x607 
Error 
The 
KMP 
has 
been 
moving 
using 
only 
its 
odometer 
data 
for 
a 
prolonged 
distance. 
Its 
location 
has 
not 
been 
updated 
by 
the 
SLAM 
or 
QR 
Code 
navigation 
system. 
The 
KMP’s 
location 
is 
not 
reliable. 
If 
the 
KMP 
is 
in 
SLAM 
navigation 
mode, 
use 
KUKA.AMR 
Suite 
to 
reinitialize 
the 
KMP’s 
location. 
If 
the 
KMP 
is 
in 
QR 
Code 
navigation 
mode, 
check 
whether 
the 
QR 
codes 
are 
properly 
affixed. 
If 
the 
ground 
is 
too 
slippery, 
limit 
the 
speed 
of 
the 
KMP. 


170/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 171 -->

KUKA.AMR 
Suite 
2.4 


Controller 
Message 
Code 
Level 
Description/Cause 
Remedy 
0x60F 
Error 
Gyro 
bias 
error 
Switch 
the 
KMP 
to 
DebugMode, 
then 
send 
an 
“Init 
Hardware” 
command 
using 
KUKA.AMR 
Suite. 
Do 
not 
move 
the 
KMP 
before 
it 
completes 
its 
hardware 
initialization 
process. 
0x610 
Warning 
The 
location 
of 
the 
KMP 
in 
the 
map 
coordinate 
system 
published 
by 
the 
SLAM 
or 
QR 
Code 
navigation 
system 
is 
unreliable. 
If 
the 
KMP 
is 
in 
SLAM 
navigation 
mode, 
use 
KUKA.AMR 
Suite 
to 
reinitialize 
the 
KMP’s 
location. 
If 
the 
KMP 
is 
in 
QR 
Code 
navigation 
mode, 
check 
whether 
the 
QR 
codes 
are 
properly 
affixed. 
If 
the 
ground 
is 
too 
slippery, 
limit 
the 
speed 
of 
the 
KMP. 
0x624 
Error 
The 
odometer 
theta 
angle 
is 
unreliable. 
Make 
sure 
no 
object 
is 
colliding 
with 
the 
KMP. 
If 
the 
ground 
is 
too 
slippery 
or 
not 
flat, 
limit 
the 
speed 
of 
the 
KMP. 
0x712 
Error 
Lifting 
command 
failed. 
Switch 
the 
KMP 
to 
DebugMode, 
then 
send 
an 
“Init 
Hardware” 
command 
using 
KUKA.AMR 
Suite. 
0x718 
Error 
Lift 
needs 
to 
be 
calibrated 
again. 
0xB07 
Error 
The 
controller 
module 
has 
received 
a 
“stop” 
command 
from 
KUKA.AMR 
Suite. 
Switch 
the 
KMP 
to 
DebugMode, 
then 
send 
a 
“Clear 
Errors” 
command 
using 
KUKA.AMR 
Suite. 
0xB28 
Error 
The 
hardware 
initialization 
process 
failed, 
or 
the 
KMP 
has 
encountered 
motor 
errors. 
Switch 
the 
KMP 
to 
DebugMode, 
then 
send 
an 
“Init 
Hardware” 
command 
using 
KUKA.AMR 
Suite. 


Troubleshooting 


11.1.3 
Viewing 
the 
LiDAR 
scan 
data 
The 
real-time 
LiDAR 
data 
can 
be 
inspected. 
This 
can 
be 
helpful 
to 
diagnose 
when 
the 
LiDAR 
detects 
“ghost” 
obstacles. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
171/190

<!-- export-segment: 172 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting
Fig. 
11-3: 
Viewing 
LiDAR 
scans 


Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
Status 
> 
Laser. 
2. 
Switch 
to 
the 
desired 
tab 
(Front 
or 
rear 
LiDAR). 
3. 
Click 
the 
Query 
button. 
The 
live 
laser 
scanner 
data 
is 
displayed. 
The 
blue 
rectangle 
at 
the 
center 
represents 
the 
KMP 
with 
the 
yellow 
part 
representing 
its 
front. 
Laser 
scanner 
points 
are 
shown 
as 
green 
points. 
4. 
(Optional) 
To 
measure 
the 
distance 
between 
two 
points, 
follow 
these 
steps: 
• 
Click 
on 
the 
ruler 
button. 
• 
Left-click 
to 
select 
the 
first 
point. 
A 
small 
red 
circle 
is 
displayed. 
• 
Left-click 
to 
select 
the 
second 
point. 
A 
red 
line 
is 
drawn 
between 
the 
two 
points 
and 
the 
distance 
between 
them 
is 
displayed. 
• 
To 
turn 
off 
the 
distance 
measurement 
function, 
click 
the 
ruler 
icon 
button 
again. 
5. 
Click 
the 
Close 
button 
to 
end 
the 
laser 
points 
data 
transmission 
between 
the 
KMP 
and 
KUKA.AMR 
Suite. 
NOTICE
• 
Do 
not 
forget 
to 
click 
the 
Close 
button 
to 
end 
the 
laser 
points 
data 
transmission 
between 
the 
KMP 
and 
KUKA.AMR 
Suite. 
• 
There 
is 
no 
map 
context. 
• 
If 
no 
laser 
points 
are 
displayed 
after 
clicking 
the 
Query 
button, 
contact 
KUKA 
support. 
11.1.4 
Viewing 
LiDAR 
point 
cloud 
and 
location 
status 
When 
the 
KMP 
reports 
an 
unreliable 
location 
or 
a 
“ghost” 
obstacle, 
it 
is 
important 
to 
check 
the 
point 
clouds 
and 
location 
status 
within 
the 
map 
in 
use. 


172/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 173 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting
Fig. 
11-4: 
Location 
Initialization 


Procedure 


1. 
Navigate 
to 
Navigation 
> 
Location 
> 
InitLocation. 
2. 
Click 
the 
Map 
Refresh 
button 
to 
view 
the 
map 
and 
the 
location 
status. 
The 
KMP 
icon 
indicates 
the 
pose 
of 
the 
KMP 
in 
the 
map; 
and 
the 
red 
points 
indicate 
the 
LiDAR 
point 
cloud 
as 
seen 
by 
the 
KMP. 
3. 
Verify 
that 
the 
map 
in 
use 
is 
correct. 
The 
name 
of 
the 
map 
is 
displayed 
in 
the 
upper 
left 
corner. 
If 
the 
active 
map 
is 
incorrect, 
switch 
the 
KMP 
to 
the 
correct 
map. 
Refer 
to 
(>>> 
7.1.9 
"Activating 
a 
map 
on 
the 
KMP" 
Page 
83). 
4. 
Check 
the 
localization 
quality 
of 
the 
KMP. 
The 
localization 
quality 
is 
displayed 
in 
the 
upper 
left 
corner. 
If 
it 
is 
not 
“RELIABLE”, 
execute 
the 
location 
initialization 
process. 
Refer 
to 
(>>> 
7.2 
"Localizing 
the 
KMP 
on 
a 
SLAM 
map" 
Page 
88). 
5. 
Check 
whether 
the 
point 
cloud 
match 
with 
the 
map 
boundaries. 
If 
there 
is 
a 
significant 
deviation 
between 
the 
point 
cloud 
and 
the 
map 
boundaries, 
execute 
the 
location 
initialization 
process. 
6. 
Check 
whether 
there 
are 
areas 
with 
noise 
in 
the 
map. 
They 
can 
cause 
the 
KMP 
to 
falsely 
detect 
obstacles. 
If 
so, 
clean 
the 
map 
and 
configure 
the 
KMP 
to 
use 
the 
cleaned 
version. 
7. 
If 
there 
is 
no 
point 
cloud 
shown, 
contact 
KUKA 
for 
support. 
NOTICE
• 
Scroll 
the 
mouse 
wheel 
up(down) 
to 
zoom 
in(out). 
• 
Right-click 
and 
drag 
to 
move 
the 
image. 
11.1.5 
Viewing 
the 
obstacle 
map 
When 
the 
KMP 
detects 
an 
obstacle 
in 
its 
path, 
KUKA.AMR 
OS 
generates 
an 
obstacle 
map 
that 
consists 
of 
the 
obstacles’ 
position 
in 
the 
designated 
path. 
This 
obstacle 
map 
is 
useful 
when 
diagnosing 
root 
causes 
of 
the 
KMP 
stoppage 
due 
to 
collision 
detection. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
173/190

<!-- export-segment: 174 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting
Fig. 
11-5: 
Obstacle 
map 



• 
The 
KMP 
is 
represented 
by 
the 
black 
rectangle 
with 
a 
red 
square 
in 
the 
center. 
• 
The 
white 
areas 
represent 
obstacles 
seen 
by 
the 
KMP. 
• 
The 
red 
solid 
line 
indicates 
the 
path 
that 
the 
KMP 
is 
following. 
• 
The 
red 
dashed 
box 
indicates 
the 
projected 
position 
of 
the 
KMP 
at 
collision. 
Procedure 


1. 
Navigate 
to 
BaseInfo 
> 
Status 
> 
ObstacleMap. 
2. 
Click 
the 
Query 
button 
to 
view 
the 
obstacle 
map. 
The 
live 
map 
is 
displayed. 
3. 
(Optional) 
To 
measure 
the 
distance 
between 
two 
points, 
follow 
these 
steps: 
• 
Click 
on 
the 
ruler 
icon 
button. 
• 
Left-click 
to 
select 
the 
first 
point. 
A 
small 
red 
circle 
is 
displayed. 
• 
Left-click 
to 
select 
the 
second 
point. 
A 
red 
line 
is 
drawn 
between 
the 
two 
points 
and 
the 
distance 
between 
them 
is 
displayed. 
• 
To 
turn 
off 
the 
distance 
measurement 
function, 
click 
the 
ruler 
icon 
button 
again. 
4. 
Click 
Close 
to 
stop 
the 
map 
image 
transmission. 
NOTICE
• 
Scroll 
the 
mouse 
wheel 
up 
(down) 
to 
zoom 
in 
(out). 
• 
Left-click 
and 
drag 
to 
move 
the 
image. 
11.1.6 
Viewing 
QR 
code 
detection 
results 
KUKA.AMR 
Suite 
allows 
the 
user 
to 
inspect 
the 
QR 
Code 
detection 
quality 
of 
both 
the 
upward 
and 
downward 
facing 
cameras. 


Procedure 


1. 
Switch 
the 
KMP 
to 
DebugMode. 
2. 
Navigate 
to 
BaseInfo 
> 
Status 
> 
CameraStatus. 
174/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 175 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting
Fig. 
11-6: 
QR 
code 
detection 
results 


Button 
Description 
Notes 
Lamp 
On 
Lamp 
Off 
Turn 
the 
upward-facing 
light 
on. 
Turn 
the 
upward-facing 
light 
off. 
The 
lamp 
light 
for 
the 
down-facing 
camera 
is 
on 
by 
default. 
The 
button 
label 
toggles 
between 
“Lamp 
On” 
and 
“Lamp 
Off”. 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
175/190

<!-- export-segment: 176 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting 


Button 
Description 
Notes 
Play 
The 
images 
captured 
by 
the 
camera 
are 
transmitted 
in 
real-time 
to 
the 
KUKA.AMR 
Suite 
for 
display. 
The 
button 
label 
toggles 
between 
“Play” 
and 
“Stop”. 
In 
non-auto 
mode, 
when 
the 
“Play” 
button 
of 
the 
up 
camera 
image 
is 
clicked, 
KUKA.AMR 
Suite 
activates 
the 
upper 
vision 
detection 
function 
of 
the 
KMP 
and 
switches 
the 
KMP 
to 
the 
corresponding 
QR 
code 
detection 
mode 
based 
on 
whether 
the 
KMP 
payload 
plate 
is 
lifted 
or 
not. 
In 
non-auto 
mode, 
when 
the 
“Stop” 
button 
of 
the 
up 
camera 
image 
is 
clicked, 
KUKA.AMR 
Suite 
resets 
the 
QR 
code 
detection 
mode 
of 
the 
KMP, 
enabling 
only 
the 
ground 
code 
detection 
function. 
In 
auto 
mode, 
when 
the 
“Play/Stop” 
button 
of 
the 
up 
camera 
image 
is 
clicked, 
KUKA.AMR 
Suite 
does 
not 
switch 
the 
QR 
code 
detection 
mode 
of 
the 
KMP. 
Stop 
Stop 
the 
image 
transmission. 
Record 
Clicking 
this 
button 
allows 
the 
user 
to 
save 
a 
recording 
of 
the 
captured 
images. 
The 
user 
is 
prompted 
for 
a 
local 
save 
directory. 
The 
video 
is 
automatically 
named 
as 
“[timeStamp]_Up/ 
Dn.mp4”, 
e.g. 
“2024-07-17-13-00-00_Dn.mp4”. 
The 
button 
label 
toggles 
between 
“Record” 
and 
“Stop 
Record”. 
Stop 
Record 
Stop 
the 
recording. 
Capture 
Clicking 
this 
button 
allows 
the 
user 
to 
save 
the 
current 
image. 
The 
user 
is 
prompted 
for 
a 
local 
save 
directory. 
The 
image 
is 
automatically 
named 
as 
“[timeStamp]_Up/ 
Dn.jpg”. 
e.g. 
“2024-07-17-13-24-56_Dn.jpg”. 
Enlarge 
Enlarges 
the 
image 
to 
fit 
the 
three 
areas 
of 
the 
tab. 
The 
button 
label 
toggles 
between 
“Enlarge” 
and 
“Restore”.Restore 
Restore 
the 
image 
display. 


176/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 177 -->

KUKA.AMR 
Suite 
2.4 


11.1.7 
Viewing 
the 
safety 
PLC 
status 
The 
most 
important 
functions 
of 
the 
safety 
controller 
interface 
are: 


• 
Viewing 
the 
PLC 
status. 
• 
Setting 
the 
safety 
controller 
case. 
• 
Setting 
the 
motor 
holding 
and 
un-holding 
gates. 
• 
Configuring 
the 
important 
parameters 
of 
the 
safety 
controller. 
SICK 
PLC 
(1500P) 



Fig. 
11-7: 
SICK 
PLC 


To 
view 
the 
PLC 
Status, 
click 
the 
Read 
button. 
The 
page 
automatically 
switches 
to 
the 
SICK 
PLC 
tab, 
and 
displays 
the 
current 
safety 
controller 
IO 
status. 


The 
Safety 
Controller 
CaseSelect 
case 
can 
be 
set 
in 
the 
SpecialCase 
tab. 
Click 
the 
Set 
button 
to 
save. 


KUKA 
PLC 
(1500P/600P) 



Fig. 
11-8: 
KUKA 
PLC 


To 
view 
the 
PLC 
Status, 
click 
the 
Read 
button. 
The 
page 
automatically 
switches 
to 
the 
KUKA 
PLC 
tab, 
and 
displays 
the 
current 
safety 
controller 
IO 
status. 


The 
Safety 
Controller 
CaseSelect 
case 
can 
be 
set 
in 
the 
SpecialCase 
tab. 


Troubleshooting 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
177/190

<!-- export-segment: 178 -->

Troubleshooting 


KUKA.AMR 
Suite 
2.4 


Click 
the 
Set 
button 
to 
save. 


SICK 
PLC 
600S 
(600S-2) 



Fig. 
11-9: 
SICK 
PLC 
600S-2 


To 
view 
the 
PLC 
Status, 
click 
the 
Read 
button. 
The 
page 
automatically 
switches 
to 
the 
SICK 
PLC 
600S 
tab, 
and 
displays 
the 
current 
safety 
controller 
IO 
status. 


The 
Safety 
Controller 
CaseSelect 
case 
can 
be 
set 
in 
the 
SpecialCase 
tab. 
Click 
the 
Set 
button 
to 
save. 


BECKHOFF 
PLC 
(3000P) 



Fig. 
11-10: 
BECKHOFF 
PLC 


To 
view 
the 
PLC 
Status, 
click 
the 
Read 
button. 
The 
page 
automatically 
switches 
to 
the 
BECKHOFF 
PLC 
tab, 
and 
displays 
the 
current 
safety 
controller 
IO 
status. 


The 
Safety 
Controller 
CaseSelect 
case 
can 
be 
set 
in 
the 
SpecialCase 
tab. 
Click 
the 
Set 
button 
to 
save. 


178/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 179 -->

KUKA.AMR 
Suite 
2.4 


Safety 
PLC 
function 
setting 



Fig. 
11-11: 
Safety 
PLC 
function 
setting 


Item 
Designation 
Description 
1 
Encoder 
parameters 
• 
Setting 
the 
zero 
position 
of 
encoders. 
• 
Calibrating 
the 
inclination 
sensor. 
• 
Activating 
or 
deactivating 
the 
EVC 
function. 
Note: 
These 
operations 
must 
only 
be 
performed 
by 
trained 
personnel. 
2 
Viewing 
Li-
DAR 
case 
number 
Click 
Read 
to 
view 
the 
current 
case 
number 
of 
the 
two 
LiDARs. 


Troubleshooting 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
179/190

<!-- export-segment: 180 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting 


Item 
Designation 
Description 
3 
Motor 
brake 
release 
test 
Note: 
This 
function 
is 
only 
used 
for 
motor 
brake 
test, 
and 
can 
only 
be 
performed 
by 
trained 
personnel. 
1. 
Login 
as 
advanced 
user. 
2. 
Select 
the 
KMP. 
3. 
Switch 
the 
KMP 
to 
Debug 
Mode. 
4. 
Navigate 
to 
Controller 
page. 
5. 
Click 
Clear 
Controller 
Errors. 
6. 
Click 
Disable 
Motor. 
7. 
Navigate 
to 
BaseInfo 
> 
Status 
> 
SafetyPLC. 
8. 
Open 
SafetyCheck 
tab 
9. 
Select 
a 
motor 
10. 
Click 
SetOpen. 
11. 
Click 
GetBrakeStatus 
to 
view 
the 
brake 
status. 
Motor 
brake 
test 
Note: 
This 
function 
is 
only 
used 
for 
motor 
brake 
test, 
and 
can 
only 
be 
performed 
by 
trained 
personnel. 
1. 
Login 
as 
advanced 
user. 
2. 
Select 
the 
KMP. 
3. 
Switch 
the 
KMP 
to 
Debug 
Mode. 
4. 
Navigate 
to 
Controller 
page. 
5. 
Click 
Clear 
Controller 
Errors. 
6. 
Click 
Disable 
Motor. 
7. 
Navigate 
to 
BaseInfo 
> 
Status 
> 
SafetyPLC. 
8. 
Open 
SafetyCheck 
tab 
9. 
Select 
a 
motor 
10. 
Click 
SetBrake. 
11. 
Click 
GetBrakeStatus 
to 
view 
the 
brake 
status. 


Status 
(600S-2, 
SickPLC, 
BeckhoffPLC 
only) 


Indicator 
light 
variable 
name 
Green 
light 
Red 
light 
(Involves 
Robot 
Stop) 
White 
light 
AUTO 
Mode 
State 
at 
automatic 
mode 
Not 
automatic 
mode. 
Manual 
Mode 
State 
at 
manual 
mode 
Not 
manual 
mode 
RemoteMode 
T1 
Manual 
Override 
State 
at 
remote 
mode 
T1 
Not 
remote 
mode 
T1 
RemoteMode 
T2 
State 
at 
remote 
mode 
T2 
Not 
remote 
mode 
T2 
Brake 
Release 
Brake 
release 
Brake 
locking 
VehicleLock 
Status 
State 
at 
vehicle 
lock 
VehicleLock 
release 
DriveBrakes 
OpenAllowed 
Traveling 
motor 
brake 
is 
opening 
DriveBrakes 
release 


180/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 181 -->

KUKA.AMR 
Suite 
2.4 


Indicator 
light 
variable 
name 
Green 
light 
Red 
light 
(Involves 
Robot 
Stop) 
White 
light 
LiftBrakes 
OpenAllowed 
Lift 
motor 
brake 
is 
opening 
LiftBrakes 
release 
LoadUp 
Load 
up 
status 
Not 
Load 
up 
IsSpecialCase 
State 
at 
special 
case 
State 
at 
normal 
case 
Motion 
Allow 
Allow 
robot 
motion 
Quit 
motion 
Warning 
Field 
Violated 
Warning 
field 
violated 
Normal 
IsOverSpeed 
Over 
speed 
but 
not 
robot 
stop 
Normal 
StopCategorie 
VelocityLimit 
Overspeed 
and 
robot 
stop 
Normal 
StopCategorie 
HardwareError 
Hardware 
error 
robot 
stop 
Normal 
StopCategorie 
EmergencyStop 
Emergency 
stop 
Normal 
StopCategorie 
SafeBrakeViolated 
SafeBrake 
violated 
robot 
stop 
Normal 
PersonDetectViolated 
Pedestrian 
stop 
detected 
Normal 
StopCategorie 
ObstacleDetection 
Obstacle 
stop 
detected 
Normal 
SafetyCircuitError 
Abnormal 
state 
of 
safety 
circuit 
Normal 
SS1 
SS1 
pull 
down 
Normal 
IsResetStatus 
State 
at 
reset 
state 
Normal 
Need 
Reset 
Pressed 
Need 
to 
press 
reset 
button 
Normal 
Protect 
Fields 
Violated 
Safety 
protect 
fields 
violated 
Normal 
HandleConnect 
Handle 
is 
connected 
Handle 
is 
not 
connected 


Safety 
PLC 
types 


The 
safety 
PLC 
in 
the 
KMP 
depends 
on 
the 
KMP 
type. 
The 
table 
below 
shows 
the 
relationship 
between 
the 
KMP 
models 
and 
the 
type 
of 
safety 
PLC 
they 
use. 


The 
tab 
widget 
in 
the 
software 
automatically 
switches 
to 
the 
appropriate 
safety 
PLC 
tab 
page 
based 
on 
the 
selected 
KMP 
type. 
However, 
there 
may 
be 
instances 
where 
the 
tab 
page 
is 
not 
switched 
correctly 
due 
to 
outdated 
versions 
of 
KUKA.AMR 
Suite 
or 
new 
KMP 
models 
that 
are 
not 
yet 
supported 
by 
the 
software. 
In 
such 
cases, 
users 
should 
ensure 
that 
the 
correct 
type 
of 
safety 
PLC 
for 
the 
KMP 
is 
selected. 


Troubleshooting 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
181/190

<!-- export-segment: 182 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting 


KMP 
Model 
Safety 
PLC 
Type 
KMP 
1500P-EU-D 
diffDrive 
SickPLC 
KMP 
1500P-EU-D-5G 
diffDrive 
KMP 
1500P-EU-DIC 
diffDrive 
KMP 
1500P-EU-DIC-5G 
diffDrive 
KMP 
1500P-EU-1.2-D 
diffDrive 
KUKAPLC 
KMP 
1500P-EU-1.2-D-5G 
diffDrive 
KMP 
1500P-EU-1.2-DIC 
diffDrive 
KMP 
1500P-EU-1.2-DIC-5G 
diff-
Drive 
KMP 
3000P-EU-2-D 
omniMove 
BeckhoffPLC 
KMP 
3000P-EU-2.2-D 
omniMove 
KMP 
600S-2 
diffDrive(-E-3D) 
SickPLC 
600S 
KMP 
600S-2 
diffDrive(-U-3D) 
KMP 
600P-EU-D 
diffDrive 
KUKAPLC 
KMP 
600P-EU-D-5G 
diffDrive 
KMP 
600P-EU-DIC 
diffDrive 
KMP 
600P-EU-DIC-5G 
diffDrive 
KMP 
600P-EU-1.2-D 
diffDrive 
KMP 
600P-EU-1.2-D-5G 
diffDrive 
KMP 
600P-EU-1.2-DIC 
diffDrive 
KMP 
600P-EU-1.2-DIC-5G 
diffDrive 


11.2 
Obtaining 
logs 
11.2.1 
Obtaining 
KUKA.AMR 
OS 
logs 
Procedure 
1. 
Navigate 
to 
Log 
> 
GetLog. 
Fig. 
11-12: 
Getting 
logs 
of 
KUKA.AMR 
OS 


2. 
Select 
the 
KMP. 
3. 
Select 
the 
StartTime 
and 
the 
EndTime. 
182/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 183 -->

R 
Suite 
2.4 


4. 
Select 
the 
localizer 
issue 
if 
needed. 
‒The 
start 
time 
must 
be 
earlier 
than 
the 
time 
when 
the 
error 
occurred. 


‒The 
end 
time 
must 
be 
later 
than 
the 
time 
when 
the 
error 
occurred. 


‒If 
the 
KMP 
reports 
location-related 
errors, 
e.g. 
0x605, 
0x607, 
then 
the 
“localizer 
issue” 
checkbox 
must 
be 
checked. 
The 
time 
period 
should 
be 
no 
more 
than 
15 
minutes 
with 
the 
following 
restrictions: 


‒StartTime 
should 
be 
ten 
minutes 
before 
the 
time 
when 
the 
error 
occurred. 
‒EndTime 
should 
be 
three 
minutes 
after 
the 
time 
when 
the 
error 
occurred. 


‒Generally, 
there 
is 
no 
need 
to 
select 
"OnlyGetLocalizerLog" 
unless 
you 
specifically 
want 
to 
retrieve 
logs 
of 
location 
module 
only. 


5. 
Click 
the 
GetLog 
button. 
The 
output 
is 
displayed 
in 
the 
text 
area 
(log 
information), 
and 
the 
final 
log 
zip 
file 
is 
saved 
to 
the 
local 
PC. 
The 
path 
of 
the 
zip 
file 
is 
shown 
at 
the 
end 
of 
the 
output. 
NOTICE
Make 
sure 
that 
“Start 
Time” 
and 
“End 
Time” 
are 
in 
the 
reference 
of 
the 
KMP 
Time. 
If 
there 
is 
a 
significant 
time 
difference 
between 
the 
KMP 
Time 
and 
the 
local 
PC 
Time, 
it 
is 
suggested 
to 
get 
log 
based 
on 
the 
KMP 
Time 
first 
and 
then 
perform 
a 
KMP 
Time 
synchronization. 
Refer 
to 
(>>> 
5.5 
"Time 
synchronization" 
Page 
39). 



Troubleshooting 


Fig. 
11-13: 
AMR 
time 
and 
local 
time 
difference 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
183/190

<!-- export-segment: 184 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting 


11.2.2 
Obtaining 
reflective 
sticker 
detection 
logs 
When 
the 
task 
of 
entering 
the 
bracket 
through 
the 
reflective 
sticker 
model 
fails, 
the 
reason 
for 
the 
failure 
can 
be 
analyzed 
through 
this 
interface. 
This 
function 
is 
available 
in 
KUKA.AMR 
OS 
2.2.x 
or 
later. 


Procedure 


1. 
Navigate 
to 
Log 
> 
RefletorLog. 
2. 
Select 
the 
desired 
KMP. 
3. 
Select 
the 
StartTime 
and 
the 
EndTime. 
4. 
Click 
the 
Get 
Log 
button. 
The 
output 
is 
displayed 
in 
the 
left 
column. 
The 
log 
is 
saved 
to 
the 
local 
PC. 
The 
specific 
path 
is 
KS2.0 
directory 
\ 
logs 
\ 
ReflectorLog 
\ 
*. 
Raw. 
Fig. 
11-14: 
Getting 
reflective 
logs 
Analyzing 
the 
reflective 
sticker 
logs 


• 
Click 
the 
SelectLog 
button 
to 
select 
the 
reflective 
sticker 
log 
file. 
The 
detection 
result 
is 
displayed. 
Fig. 
11-15: 
Reflective 
log 
display 


184/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 185 -->

KUKA.AMR 
Suite 
2.4 


The 
points 
in 
the 
figure 
represent 
the 
point 
cloud 
scanned 
by 
the 
LiDAR. 
Red 
indicates 
that 
the 
reflection 
intensity 
of 
the 
point 
is 
greater 
than 
the 
reflection 
intensity 
threshold. 


Black 
indicates 
that 
it 
is 
lower 
than 
the 
reflection 
intensity 
threshold. 
The 
dashed 
box 
represents 
the 
outline 
of 
the 
KMP. 
The 
green 
line 
in 
front 
of 
the 
KMP 
represents 
the 
line 
connecting 
the 
cen


ters 
of 
the 
two 
reflective 
stickers. 


The 
red 
coordinate 
system 
represents 
the 
coordinates 
of 
the 
target 
point 
identified 
by 
the 
reflective 
stickers. 
Measurements 
can 
be 
performed 
as 
described 
in 
(>>> 
11.1.3 
"Viewing 
the 


LiDAR 
scan 
data" 
Page 
171). 


11.2.3 
Obtaining 
fine 
localization 
logs 
This 
function 
is 
available 
in 
KUKA.AMR 
OS 
2.2.x 
or 
later. 


Procedure 


1. 
Navigate 
to 
Log 
> 
FineLocalizationLog. 
2. 
Select 
the 
desired 
KMP. 
3. 
Select 
the 
StartTime 
and 
the 
EndTime. 
4. 
Click 
the 
Get 
Log 
button. 
The 
output 
is 
displayed 
in 
the 
left 
column. 
The 
log 
is 
saved 
to 
the 
local 
PC. 
The 
specific 
path 
is 
KS2.0 
directory 
\ 
logs 
\ 
FineLocalizationLog 
\ 
*. 
Raw. 
Analyzing 
fine 
localization 
logs 


1. 
Click 
the 
SelectLog 
button 
to 
select 
the 
Fine 
Localization 
log 
file. 
2. 
The 
detection 
result 
is 
displayed. 
• 
The 
black 
dashed 
box 
represents 
the 
outline 
of 
the 
KMP. 
• 
The 
black 
dots 
represent 
the 
LiDAR 
point 
cloud. 
• 
The 
green 
box 
in 
front 
of 
the 
KMP 
represents 
the 
outline 
of 
the 
rack. 
• 
The 
larger 
purple 
box 
represents 
the 
free 
space 
in 
the 
rack 
model. 
• 
The 
smaller 
four 
boxes 
represent 
the 
legs 
of 
the 
rack. 
• 
The 
coordinate 
system 
in 
the 
middle 
represents 
the 
pose 
of 
the 
rack 
recognition 
result. 
Troubleshooting 


Fig. 
11-16: 
Result 
of 
fine 
localization 
log 
analysis 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
185/190

<!-- export-segment: 186 -->

KUKA.AMR 
Suite 
2.4 


Troubleshooting 


In 
the 
following 
figure, 
the 
results 
of 
detecting 
a 
charger 
are 
shown. 


• 
The 
black 
dashed 
box 
represents 
the 
outline 
of 
the 
KMP. 
• 
The 
black 
dots 
represent 
the 
LiDAR 
points 
cloud. 
• 
The 
purple 
line 
segment 
represents 
the 
outline 
of 
the 
charging 
station. 
• 
The 
coordinate 
system 
represents 
the 
pose 
of 
the 
charging 
station 
recognition 
result. 
Fig. 
11-17: 
Result 
of 
fine 
localization 
log 
analysis 


186/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 187 -->

KUKA.AMR 
Suite 
2.4 


12 
KUKA 
Service 


12.1 
Requesting 
support 
Introduction 


This 
documentation 
provides 
information 
on 
operation 
and 
control 
and 
supports 
you 
during 
troubleshooting. 
For 
further 
support, 
please 
contact 
your 
local 
subsidiary. 


Information 


The 
following 
information 
is 
required 
for 
processing 
a 
support 
request: 


• 
Description 
of 
the 
problem 
including 
information 
on 
the 
duration 
and 
frequency 
of 
the 
fault 
• 
The 
greatest 
possible 
amount 
of 
information 
about 
the 
hardware 
and 
software 
components 
of 
the 
overall 
system 
The 
following 
list 
gives 
an 
indication 
of 
the 
information 
which 
is 
relevant 
in 
many 
cases: 


‒Model 
and 
serial 
number 
of 
the 
kinematic 
system, 
e.g. 
the 
manipulator 
‒Model 
and 
serial 
number 
of 
the 
controller 
‒Model 
and 
serial 
number 
of 
the 
energy 
supply 
system 
‒Designation 
and 
version 
of 
the 
system 
software 
‒Designations 
and 
versions 
of 
other 
software 
components 
or 
modifications 


‒System 
software 
diagnosis 
package 
Additionally 
for 
KUKA 
Sunrise: 
Existing 
projects 
including 
applications 


For 
versions 
of 
KUKA 
System 
Software 
older 
than 
V8: 
Archive 
of 
the 
software 
(Diagnosis 
package 
is 
not 
yet 
available 
here.) 
‒Application 
used 
‒External 
axes 
used 


12.2 
KUKA 
Customer 
Support 
The 
contact 
details 
of 
the 
local 
subsidiaries 
can 
be 
found 
at: 
www.kuka.com/customer-service-contacts 


KUKA 
Service 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
187/190

<!-- export-segment: 188 -->

KUKA 
Service 


KUKA.AMR 
Suite 
2.4 


188/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 189 -->

KUKA.AMR 
Suite 
2.4 


Index 


A 


Advanced 
user 
interface................................14 
AMR..................................................................8 


B 


BECKHOFF 
PLC 
(3000P)............................178 


C 


Cancel 
task...................................................158 
Charge 
task..................................................158 
Configuration...................................................29 
Configuring 
asymmetrical 
upper-mounted 
equipment.......................................................59 
Configuring 
obstacle 
avoidance 
strategies..145 
Configuring 
symmetrical 
upper-mounted 
equipment.......................................................58 
Core 
panel........................................................8 
Creating 
a 
safety 
strategy............................127 


D 


Deploying......................................................131 
Diagnosis 
package.......................................187 
Drawing 
a 
curved 
edge................................144 


E 


EditBox 
introduction......................................141 
Editing 
a 
safety 
strategy..............................127 
Environment....................................................74 
Example 
paths................................................74 


G 


GIMP...............................................................79 
Graphical 
user 
interface.................................13 


I 


Importing/Exporting 
a 
safety 
strategy..........127 
IMU................................................................... 
8 
Installation.......................................................11 
Intended 
use.....................................................9 
Introduction.......................................................7 
Invalid 
(ignored) 
area 
expansion 
offset.........43 
IPC....................................................................8 


K 


KMP..................................................................8 
KMP 
battery 
strategy......................................41 
KMP 
list 
management....................................15 
KMP 
states.....................................................15 


Knowledge, 
required.........................................7 
KUKA 
Customer 
Support.............................187 
KUKA 
PLC 
(1500P/600P)............................177 
KUKA 
Service...............................................187 
KUKA.AMR 
OS 
control 
module...................167 


L 


Landmark..........................................................8 
Leg 
filter 
explanation....................................103 
Licenses............................................................8 
LiDAR 
..............................................................8 
Lift 
task.........................................................158 
Log 
analysis.........................................184, 
185 


M 


Map 
editing.....................................................79 
Map 
management.........................................139 
Map 
toolbox....................................................79 
Mapping 
path..................................................74 
Marking 
a 
point 
by 
the 
KMP........................143 
Misuse...............................................................9 
Model 
Coordinate 
System............................103 
Model 
management......................................103 
Modifying 
controller 
module 
parameters....... 
66 
Move 
task.....................................................158 


O 


Obstacle 
avoidance 
management............... 
126 
Obstacle 
detection 
concepts..........................43 
Obstacle 
detection 
zone.................................43 
Odometer..........................................................8 
Offset 
information...........................................86 


P 


Pose..................................................................8 
Product 
description...........................................9 


Q 


Querying 
a 
safety 
strategy...........................127 
Querying 
controller 
module 
parameters........66 


R 


Regular 
editing............................................. 
141 
Regular 
user 
interface....................................14 
Rotation 
safe 
area 
expansion 
offset..............43 


S 


Safety 
field......................................................43 
Safety 
instructions............................................7 
Safety 
PLC 
function 
setting.........................179 
SICK 
PLC 
(1500P).......................................177 


KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025 
www.kuka.com 
| 
189/190

<!-- export-segment: 190 -->

KUKA.AMR 
Suite 
2.4 


SICK 
PLC 
600S 
(600S-2)............................178 
SLAM................................................................8 
Stop 
motion....................................................19 
Support 
request............................................187 
Switching 
between 
“QR 
Mode” 
and 
“Hybrid 
Navigation”....................................................126 
Switching 
between 
operating 
modes.............15 
Switching 
from 
advanced 
to 
regular 
user 
interface..........................................................15 
Switching 
from 
regular 
to 
advanced 
user 
interface..........................................................14 
System 
requirements......................................11 


T 


Target 
group..................................................... 
7 
Terms 
used.......................................................8 
ToolBox 
Introduction.....................................139 
Trademarks.......................................................7 
Transport 
task...............................................158 
Troubleshooting............................................ 
167 


U 


Upgrading..................................................... 
131 
Upper 
and 
lower 
limit 
of 
the 
Z-axis 
detection 
range 
and 
safety 
field 
in 
specific 
scenarios..43 


V 


View 
the 
current 
navigation 
mode...............126 
Viewing 
real-time 
navigation 
mode..............126 


W 


Warnings...........................................................7 


190/190 
| 
www.kuka.com 
KUKA.AMR 
Suite 
2.4 
V2 
| 
Issued: 
25.07.2025

<!-- export-segment: 191 -->

