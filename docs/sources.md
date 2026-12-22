# Sources

Read in November 2026. Manufacturer documents and other people's schematics are linked, not copied: they belong to their authors.

## BTicino and Legrand

* [Automation and energy management guide, R G9499/1](https://leonardocanducci.org/wiki/tp3/_media/guida_myhome_bticino.pdf)
* [MyHOME_Up installation guide](https://imatfelco.it/wp-content/uploads/2020/12/GUIDA-TECNICA-MY-HOME-UP-BTICINO.pdf)
* [Video door entry guide 2025](https://professionisti.bticino.it/sites/default/files/2025-03/Guida%20videocitofonia%202025.pdf)
* [E46ADCN/127 sheet](https://dar.bticino.com/asset/Documents/U1872D.pdf)
* [SCS/SCS interface sheet](https://dar.bticino.it/asset/Documents/BT00567_a_IT.pdf)
* [344652 indoor unit](https://catalogo.bticino.it/pdf/scheda-prodotto/BTI-344652)
* [346050 power supply](https://catalogo.bticino.it/pdf/scheda-prodotto/BTI-346050) and its [technical sheet](https://www.elettroonline.it/wp-content/uploads/2017/09/Alimentatore-346050-scheda-tecnica.pdf)
* [F454 sheet](https://www.wlk.eu/images/user/F454.pdf), [MH202 sheet](https://www.wlk.eu/images/user/MH202.pdf)
* [OpenWebNet documents](https://developer.legrand.com/local-interoperability/)

## Community

* guidopic (G. Pagani): [SCSgate](https://guidopic.altervista.org/eibscsgt/interface.html), [ESP SCSgate](https://guidopic.altervista.org/alter/espscsgate.html) and its [schematic](https://guidopic.altervista.org/esp_scsgate/espscsgate_sch.pdf), [EibSCSgt](https://guidopic.altervista.org/alter/eibscsgt.html), [PIC firmware](https://github.com/gdluck/PIC_scsgate)
* Michael Stapelberg: [decoding](https://michael.stapelberg.ch/posts/2020-09-28-nuki-scs-bticino-decoding/), [receive and transmit circuits](https://michael.stapelberg.ch/posts/2020-11-30-scs-processing-microcontroller/), [intercom backpack](https://michael.stapelberg.ch/posts/2021-03-13-smart-intercom-backpack/)
* [ESPHome SCS Bridge](https://github.com/r0bb10/ESPHome-SCS-Bridge)
* salviador: [Arduino and ESP8266 interface](https://github.com/salviador/Biticino), [Home Assistant add on](https://github.com/salviador/scs-bticino-addon)
* [SCS Shield](http://scsshields.altervista.org/)
* [Homebridge plugin](https://github.com/danlapid/bticino_scs_hb), [OpenWebNet to MQTT bridge](https://github.com/Electix05/myhome-scs-bridge)
* [Wikipedia: Bus SCS](https://en.wikipedia.org/wiki/Bus_SCS), [OpenWebNet](https://en.wikipedia.org/wiki/OpenWebNet)

## Parts used (datasheets on LCSC)

[ESP32-C3-WROOM-02U](https://www.lcsc.com/product-detail/C2926676.html), [CA-IS3721LS](https://www.lcsc.com/product-detail/C5121216.html), [LM393](https://www.lcsc.com/product-detail/C7955.html), [SN74LVC1G17](https://www.lcsc.com/product-detail/C19829662.html), [SI2310](https://www.lcsc.com/product-detail/C2938374.html), [ME6203](https://www.lcsc.com/product-detail/C87842.html), [MB10S](https://www.lcsc.com/product-detail/C2488.html), [SMBJ33A](https://www.lcsc.com/product-detail/C353366.html). The full list is in [the BOM](../production/bom-jlcpcb.csv).
