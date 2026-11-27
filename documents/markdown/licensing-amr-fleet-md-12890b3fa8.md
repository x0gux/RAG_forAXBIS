---
sidebar_position: 3
---
# Licensing KUKA.AMR Fleet

## Introduction
For intellectual property protection, KUKA.AMR Fleet should run with license. Each computer or server has its own unique certificate file for authentication. We use \*.ksi file, which extension is only used in KUKA, to get the unique information of the computer. A request via Email is needed to get the corresponding KUKA.AMR Fleet license file (\*.kcert) . Then after importing the KUKA.AMR Fleet license file (\*.kcert) with a private key, KUKA.AMR Fleet is ready for use.

:::note

If KUKA.AMR Fleet is running in a virtual machine (debian or ubuntu) of windows, please get *.ksi file in virtual machine.

:::

If you haven't received the license key with your delivery notice, proceed with the following process.
If you already have a private key, refer to [Licensing KUKA.AMR Fleet](#licensing-kukaamr-fleet-1).

## Getting ksi file

1. Find "license-generator" in kmres.tgz\kmres.tar
1. Switch to root user and input password
```
sudo su
```
1. Run "start.sh" to get ksi file of linux server.
```
sh start.sh
```
or
```
. start.sh
```
1. The ksi file is generated in same path.

## Sending a request for licensing
Send an email for licensing to License.AMR@kuka.com. The ksi file should be attached.

### Email Template

> **License for KUKA.AMR Fleet – [PO-Number]**
> 
> Dear KUKA-Team,
> Please generate the license for order below.
> Find attached the *ksi-File.
> |Title|Content|
> |--|--|
> |License Type| Official License|
> |KUKA Order-Number|[PO-Number]|
> |Expected Period of License|unlimited|
> |Server Info File (\*ksi)|Upload to the attachment|
> 
> Thank you
> Best regards


## Licensing KUKA.AMR Fleet

1. If KUKA.AMR Fleet is installed for the first time or has an expired license, an error occurs when logging in KUKA.AMR Fleet.
2. The response of the license request contains a private key and a \*.kcert as attachment. Private key looks like: `2Hygm7TfByEqWk+6ZZuDfw==`.
3. Click on `Expired` at the bottom of login page.

![](./images/licensing-amr-fleet-1.png){width="40%"}
*Fig. Uploading license file*

4. Input private key and upload .kcert file.
5. If the uploading is successful, refresh the page then "Expired" has been changed into "Trial" or "Perpetual", then the licensing succeeds. License information can be checked in page "Settings" -> "System Authorization".

![](./images/licensing-amr-fleet-2.8.png){width="100%"}
*Fig. System authorization*

## Licensing errors
There are 3 possible licensing errors:
1. When the ERROR prompt shows "the license cannot be used in this server, please check whether the server information matches", confirm that the ksi file should be created in the server where the KUKA.AMR Fleet is deployed.
![](./images/licensing-wrong-license.png){width="70%"}
*Fig. Error of mismatch server information*

2. When the ERROR prompt shows "Incorrect private key", confirm whether the private key is inputted incorrectly.
![](./images/licensing-wrong-private-key.png){width="70%"}
*Fig. Error of incorrect private key*

3. When nothing shows, confirm whether fleet is starting well. You can use `docker ps -a` command to see if all services are running healthy. When running the first time, it will cost time to startup fleet. So it is recommended to wait for more than 3 minutes before licensing the fleet after starting the fleet.

