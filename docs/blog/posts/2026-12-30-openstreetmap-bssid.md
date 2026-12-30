---
date: 2026-12-30
slug: osm-bssid
---

# Geolocate with BSSIDs in OpenStreetMap

I'm adding Wi-Fi access point identifiers to OpenStreetMap (OSM) so they can be used for
geolocation. I recently edited the
[McDonald's near Crabtree in Raleigh](https://www.openstreetmap.org/node/1244314606), which now has
these tags:

```
internet_access=wlan
internet_access:bssid=20:a6:cd:f6:0a:61;20:a6:cd:f6:0a:71
internet_access:fee=no
internet_access:ssid=McDonalds Free WiFi
```

## Steps to reproduce

1. On Android, install [WiFiAnalyzer](https://f-droid.org/packages/com.vrem.wifianalyzer/) from
   F-Droid.
2. At the location, let it scan, pause scanning, then export.
3. Extract the SSID and BSSID. The export is `|` pipe separated and lists every network in range, so
   keep only the relevant one:

    ```bash
    awk -F'|' '$2 == "McDonalds Free WiFi" {print $4, $6, $3}' export.txt | sort -nr
    # -53dBm 2437MHz 20:a6:cd:f6:0a:61
    # -58dBm 5220MHz 20:a6:cd:f6:0a:71
    # -73dBm 5260MHz 20:a6:cd:f6:05:91
    # -75dBm 2462MHz f0:5c:19:b2:79:e1
    ```

    I tagged the two strongest, which look like the 2.4 GHz and 5 GHz radios of one nearby access
    point.

4. Install [Vespucci](https://f-droid.org/packages/de.blau.android/), an OSM editor, from F-Droid.
   Download the map data around the place and add the tags above.
5. Upload the changes from Vespucci to OSM.

## From BSSID to location

The Service Set Identifier (SSID) is the network name people pick from a list. Branches of a chain
usually share one, so `McDonalds Free WiFi` doesn't say which McDonald's.

The Basic Service Set Identifier (BSSID) is the 48-bit MAC address of the base station, or access
point, usually one per network name per radio. It is meant to be unique. A device that hears a
known BSSID has a good idea where it is, even indoors where GPS struggles.

[Overpass](https://wiki.openstreetmap.org/wiki/Overpass_API) can already look one up. The
optional bounding box (south, west, north, east) limits the search to the Raleigh area:

```bash
curl https://overpass.kumi.systems/api/interpreter --data-urlencode 'data=
    [out:csv(name, ref, ::lat, ::lon; false; " ")][bbox:35.7,-78.9,36.0,-78.5];
    nwr["internet_access:bssid"~"20:a6:cd:f6:0a:61"];
    out center;'
# McDonald's 15717 35.8360520 -78.6756684
```

Hardware gets swapped, just as physical signs do. The usual crowdsourced routine of surveying
periodically and fixing as needed should work great for both.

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
  how to obscure the data enough to protect people. Its founder
  [asked OSM contributors for advice](https://community.openstreetmap.org/t/mapping-wifi-bluetooth-ssids-and-cell-towers-for-geolocation/110583/9).

With OSM, people curate each entry instead of dumping in every sighting ever. The result is far
smaller, but shareable under OSM's [open license](https://www.openstreetmap.org/copyright).

## Prior art

As of 2026-12-30, not yet including my McDonald's edit,
[taginfo](https://taginfo.openstreetmap.org/) counts:

| Key | Objects | Comments |
|---|---|---|
| [`internet_access:ssid`](https://wiki.openstreetmap.org/wiki/Key:internet_access:ssid) | 25,742 | Documented, de facto |
| [`internet_access:bssid`](https://taginfo.openstreetmap.org/keys/internet_access%3Abssid) | 19 | Undocumented; 16 are Telstra payphones in Australia |
| `internet_access:wlan:bssid` | 16 | Undocumented; 7 are all zeros |
| `wifi:bssid` | 9 | Gas meters! The values are 64 bits, too long for a BSSID |
| `WIFI:BSSID` | 0 | Part of the many-protocol, abandoned [Radio Frequency proposal](https://wiki.openstreetmap.org/wiki/Proposal:Radio_Frequency) from 2016 |

I'm using `internet_access:bssid` because it is the most common and matches the established
`internet_access:ssid`. Like the payphones, I separate multiple values with `;` semicolons.

## Privacy

[Forum](https://community.openstreetmap.org/t/mapping-wifi-bluetooth-ssids-and-cell-towers-for-geolocation/110583)
participants have raised privacy and legal concerns, especially about networks in people's homes.
A worldwide database reaches far beyond earshot, and can reveal where a family's router went when
they moved.
[Researchers collected the locations of 490 million BSSIDs](https://arxiv.org/abs/2405.14975) from
Apple's service and showed how to follow devices between places.

People with privacy concerns can do both of these:

- Change the router's BSSID, especially when moving, to break that trail. OpenWrt has a
  [`macaddr` setting](https://git.openwrt.org/web/tree/docs/uci_wireless.txt), though not all
  hardware supports it.
  [Starlink randomizes BSSIDs](https://krebsonsecurity.com/2024/05/why-your-wi-fi-router-doubles-as-an-apple-airtag/)
  itself.
- [End the network name with `_nomap`](https://support.google.com/maps/answer/1725632) to opt out of
  Google's and Apple's databases.

An access point routinely broadcasts its BSSID, typically about ten times a second and unencrypted.
It's like a recording on repeat, playing a business's phone number. Anybody in earshot can hear it.
I don't understand how anyone who understands what's happening could consider plaintext radio
broadcasts private.

Of course, some people don't understand what's happening. So out of an abundance of caution, I'm okay
focusing first on hardware owned by groups, such as academic institutions, governments, and
corporations, to avoid forwarding broadcasts of identifying information.

The OSM wiki says
[private networks should not be tagged](https://wiki.openstreetmap.org/wiki/Key:internet_access#What_should_not_be_tagged),
including campus Wi-Fi only students can use. I'm guessing the motivation was to keep OSM focused on
useful facts, and the authors weren't thinking of geolocation as a use. If you can't get online,
why map it? But a device can hear a BSSID without joining the network. For geolocation, student-only
access points are useful to the general public too.
