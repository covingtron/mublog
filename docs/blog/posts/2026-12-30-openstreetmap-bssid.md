---
date: 2026-12-30
slug: osm-bssid
---

# Put your organization's BSSIDs on OpenStreetMap

If your company, school, or government office offers public Wi-Fi, OpenStreetMap (OSM) can already
say so. Here are some tags from the
[McDonald's near Crabtree in Raleigh](https://www.openstreetmap.org/node/1244314606):

```
internet_access=wlan
internet_access:fee=no
internet_access:ssid=McDonalds Free WiFi
```

I'd like to see one more tag under that `internet_access` prefix, so I recently added it there:

```
internet_access:bssid=20:a6:cd:f6:0a:61;20:a6:cd:f6:0a:71
```

## Name versus number

The Service Set Identifier (SSID) is the network name people pick from a list. Anyone can call
their network `McDonalds Free WiFi`, and branches of a chain usually share one name.

The Basic Service Set Identifier (BSSID) is the 48-bit MAC address of the base station, or access
point, usually one per network name per radio. It is meant to be unique, and it usually survives
renaming the network. A phone or laptop that hears a known BSSID has a good idea where it is, even
indoors where GPS struggles.

## A short history of location services

Several projects have matched BSSIDs to places, but none offers a Wi-Fi database anyone can
download and reuse:

- **[WiGLE](https://wigle.net/)** has collected volunteers' sightings since 2001. Its
  [license](https://wigle.net/eula.html) allows only personal, research, or educational use, and
  forbids passing the data on to others without a separate commercial agreement.
- **Apple and Google** run large proprietary databases, fed by the phones in our pockets.
- **Mozilla Location Service** started in 2013 as a more open alternative and
  [shut down in 2024](https://github.com/mozilla/ichnaea/issues/2065). It shared cell tower data,
  but legal and privacy concerns
  [kept its Wi-Fi data unpublished](https://github.com/beacondb/beacondb#beacondb).
- **[beaconDB](https://beacondb.net/)** picked up where Mozilla left off. It answers location
  queries today and plans public domain downloads, but has yet to publish any while it works out
  how to obscure the data enough to protect people.

The last two hit the same wall: collect every sighting and you collect people's homes, then can't
share the result.

OSM can start from the other end. Instead of dumping in every sighting ever, people curate each
entry: this McDonald's, these access points, checked by someone who was there. The result would be
far smaller, but shareable from the first entry, under OSM's
[open license](https://www.openstreetmap.org/copyright).

## Who does this today?

Almost nobody. As of 2026-12-30, not yet including my McDonald's edit,
[taginfo](https://taginfo.openstreetmap.org/) counts:

| Key | Objects | Comments |
|---|---|---|
| [`internet_access:ssid`](https://wiki.openstreetmap.org/wiki/Key:internet_access:ssid) | 25,742 | Documented, de facto |
| [`internet_access:bssid`](https://taginfo.openstreetmap.org/keys/internet_access%3Abssid) | 19 | Undocumented; 16 are Telstra payphones in Australia |
| `internet_access:wlan:bssid` | 16 | Undocumented; 7 are all zeros |
| `wifi:bssid` | 9 | Gas meters! The values are 64 bits, too long for a BSSID |

Payphones are a fine precedent: fixed in place, run by a company, and meant for the public.

## What about privacy?

[Forum](https://community.openstreetmap.org/t/mapping-wifi-bluetooth-ssids-and-cell-towers-for-geolocation/110583)
participants have raised privacy and legal concerns, especially about networks in people's homes.

Start with what a BSSID is. An access point typically broadcasts it about ten times a second,
unencrypted, even when the network has a password. Imagine a recording on repeat outside a shop,
reading out the shop's phone number. Anybody in earshot can hear it. Writing the number down next
to the shop's name, on a map that already shows the shop, reveals very little.

Homes are different. The recording plays there too, but few residents know it's on, and the
listener is no longer only the person in earshot. Once a number is in a worldwide database, anyone
can look it up from anywhere, and look again after the family and its router have moved.
[Researchers collected the locations of 490 million BSSIDs](https://arxiv.org/abs/2405.14975)
from Apple's service and showed how to follow devices between places.

So I'd draw the line where OSM already does. Its wiki says
[private networks should not be tagged](https://wiki.openstreetmap.org/wiki/Key:internet_access#What_should_not_be_tagged),
including campus Wi-Fi only students can use.

I'd go one step further and focus on hardware owned by a group: academic institutions,
governments, and corporations. A McDonald's access point identifies a McDonald's. An access point
owned by one person can identify that person, even by accident, so leave out home offices and
one-person businesses run from home, even if customers use the Wi-Fi.

An organization publishing its own public access points is listing its own phone number. A customer
adding McDonald's is writing down a number played aloud. Nobody should be listing their neighbor's.

## How to tag yours

1. Find your BSSIDs in your access points' admin console, or stand next to each one and scan. On
   Linux: `nmcli --fields SSID,BSSID device wifi list`
2. Keep only public networks on hardware your organization owns. Leave out staff networks, personal
   routers, phone hotspots, and anything that moves.
3. Edit your organization on [OpenStreetMap](https://www.openstreetmap.org/). Add
   `internet_access:bssid` alongside `internet_access=wlan`, separating multiple values with `;`
   semicolons. OSM values hold 255 characters, enough for 14 BSSIDs.
4. Update the tag when you replace equipment.

If your network name ends in `_nomap`, you have
[asked location services to leave you out](https://support.apple.com/en-us/102515), so skip the
tag too.

Some mappers may object, and not only over privacy. One
[argued back in 2011](https://wiki.openstreetmap.org/wiki/Talk:Key:internet_access) that Wi-Fi
signal data is hard to verify and would clutter the map. That's a good reason to leave drive-by
scans to other projects. A tag on an existing McDonald's adds no clutter, and any customer with a
laptop can check it.
