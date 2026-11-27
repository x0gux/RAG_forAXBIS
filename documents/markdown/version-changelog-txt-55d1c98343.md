log-tool(1.25) unstable; urgency=low
  * change the way to kill the log_main
  * adapt the foxy version to start log_main
 -- Joe Yao <yin.yao@kuka.com>  Mon, 2023-8-21

log-tool(1.22) unstable; urgency=low
  * adapt linux version
  * copy info and error log of localizer module
 -- Joe Yao <yin.yao@kuka.com>  Tue, 2023-5-31

log-tool(1.21) unstable; urgency=low
  * copy down images and up images
 -- Joe Yao <yin.yao@kuka.com>  Tue, 2023-5-30

log-tool(1.20) unstable; urgency=low
  * copy dynamic map update logs
  * compress the debug.log and copy it.
 -- Joe Yao <yin.yao@kuka.com>  Tue, 2023-5-30

log-tool(1.15) unstable; urgency=low
  * copy maps and model files
  * copy proto files and auto start/stop log_main

log-tool(1.12) unstable; urgency=low
  * copy reflector logs
  * copy and compress od3d logs

log-tool(1.11) unstable; urgency=low
  * stop log recorder before copy proto bags
  * copy more localizer debug and trace logs

log-tool(1.10) unstable; urgency=low

  * collect proto bags and make it optional
  * collect localizer debug.log seperately
  * change tmp log saving folder to /home/tmpLog/ to solve no permission issue

log-tool(1.2) unstable; urgency=low

  * collect more motion control logs 
  * collect more fineLocalization module logs
  * compress some of the log files before copy
  * collect localmap while copy logs

 -- Joe Yao <yin.yao@kuka.com>  Mon, 2022-10-10 15:37:00

log-tool(1.1) unstable; urgency=low

  * 1.1 add noslam.log and ip address

 -- Joe Yao <yin.yao@kuka.com>  Mon, 2022-6-13 8:40:00

log-tool(1.0) unstable; urgency=low

  * 1.0 Created.

 -- Joe Yao <yin.yao@kuka.com>  Fri, 2022-6-10 8:40:00