import copy
import json
import urllib.parse
import subprocess

def gmaps(name, lat=None, lng=None):
    if lat and lng:
        return f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
    q = urllib.parse.quote(name)
    return f"https://www.google.com/maps/search/?api=1&query={q}"

# Food Guide Database by City
food_db = {
    "Rovaniemi": {
        "good": {"name": "Restaurant Nili", "desc": "Gourmet Lapland reindeer & Arctic char", "cost": "~€55", "gmaps": gmaps("Restaurant Nili Rovaniemi")},
        "cheap": {"name": "Ravintola Roka Street Bistro", "desc": "Famous Finnish salmon soup & Lapland burgers", "cost": "€12-€16", "gmaps": gmaps("Ravintola Roka Street Bistro Rovaniemi")}
    },
    "Boden": {
        "good": {"name": "Bodensia Restaurant", "desc": "Nordic steak & local fish", "cost": "~320 SEK", "gmaps": gmaps("Quality Hotel Bodensia Restaurant")},
        "cheap": {"name": "Empes Gatukök Boden", "desc": "Legendary Swedish burger & sausage grill shack", "cost": "~85 SEK (€7)", "gmaps": gmaps("Empes Gatukök Boden")}
    },
    "Kiruna": {
        "good": {"name": "Spis Mat & Dryck", "desc": "Boutique Swedish Lapland bistro", "cost": "~350 SEK", "gmaps": gmaps("Spis Kiruna")},
        "cheap": {"name": "Empes Gatukök Kiruna", "desc": "Classic Swedish fast food & grilled burgers", "cost": "~85 SEK (€7)", "gmaps": gmaps("Empes Gatukök Kiruna")}
    },
    "Abisko": {
        "good": {"name": "Abisko Mountain Lodge Restaurant", "desc": "Gourmet regional venison & Arctic fish menu", "cost": "~450 SEK", "gmaps": gmaps("Abisko Mountain Lodge")},
        "cheap": {"name": "STF Abisko Restaurant Krogen", "desc": "Hearty daily lunch buffet & fika", "cost": "~145 SEK (€12)", "gmaps": gmaps("STF Abisko Mountain Station Restaurant")}
    },
    "Muonio": {
        "good": {"name": "Restaurant Harriniva / Torassieppi", "desc": "Authentic Finnish Lapland reindeer, salmon & wilderness buffet", "cost": "~€45-€55", "gmaps": gmaps("Harriniva Hotels Safaris Muonio")},
        "cheap": {"name": "Seo Muonio / Local Grill", "desc": "Casual highway burgers, pizza & hot soup", "cost": "€12-€16", "gmaps": gmaps("Muonio Finland")}
    },
    "Levi": {
        "good": {"name": "Restaurant Kekäle / King Crab House Levi", "desc": "Open-fire Lapland steaks, Arctic char & king crab", "cost": "~€50-€65", "gmaps": gmaps("Restaurant Kekale Levi")},
        "cheap": {"name": "Burger / Bistro Tuikku / Pihvipirtti", "desc": "Cozy fell-side burgers & hearty Lapland soups", "cost": "€14-€20", "gmaps": gmaps("Levi Ski Resort Centre")}
    },
    "Inari": {
        "good": {"name": "Restaurant Aanaar (Tradition Hotel Kultahovi)", "desc": "Celebrated Sámi & Arctic river fine dining overlooking Juutua rapids", "cost": "~€55-€70", "gmaps": gmaps("Restaurant Aanaar Inari")},
        "cheap": {"name": "PaPaNa / Cafe Sarrit (Siida)", "desc": "Warm salmon soup, reindeer burgers & local fika", "cost": "€13-€18", "gmaps": gmaps("PaPaNa Inari")}
    },
    "Kemi": {
        "good": {"name": "Restaurant Lumihiutale", "desc": "Bothnian Bay seafood & sea view dining", "cost": "~€45", "gmaps": gmaps("Restaurant Lumihiutale Kemi")},
        "cheap": {"name": "Sataman Krouvi / Kauppahalli", "desc": "Local Baltic salmon soup & smoked fish", "cost": "€12-€15", "gmaps": gmaps("Sataman Krouvi Kemi")}
    },
    "Posio": {
        "good": {"name": "Naali Lodge Table", "desc": "Local wild game & Lapland berry pairings", "cost": "~€50", "gmaps": gmaps("Naali Lodge Posio")},
        "cheap": {"name": "Ansa Makasiini / S-Market Bakery", "desc": "Cozy local bistro & fresh rye pastries", "cost": "€10-€14", "gmaps": gmaps("Ansa Makasiini Posio")}
    },
    "Iso-Syöte": {
        "good": {"name": "Restaurant Hilltop Iso-Syöte", "desc": "Fell summit panoramic view dining", "cost": "~€55", "gmaps": gmaps("Restaurant Hilltop Iso-Syöte")},
        "cheap": {"name": "Romekievari Pub", "desc": "Cozy fell pub pizza & reindeer burgers", "cost": "€14-€18", "gmaps": gmaps("Romekievari Iso-Syöte")}
    },
    "Helsinki": {
        "good": {"name": "Restaurant Savotta / Version Eatery", "desc": "Traditional Finnish feast / Autograph bistro", "cost": "~€55", "gmaps": gmaps("Restaurant Savotta Helsinki")},
        "cheap": {"name": "Vanha Kauppahalli (SOUP+MORE)", "desc": "Famous Finnish creamy salmon soup (Lohikeitto)", "cost": "€12", "gmaps": gmaps("SOUP+MORE Vanha Kauppahalli Helsinki")}
    },
    "Tallinn": {
        "good": {"name": "Rataskaevu 16 / Restaurant V", "desc": "Boutique Old Town Estonian cuisine", "cost": "~€30-€40", "gmaps": gmaps("Rataskaevu 16 Tallinn")},
        "cheap": {"name": "Kompressor Pancake Pub", "desc": "LEGENDARY giant sweet & savory pancake pub", "cost": "€6-€8", "gmaps": gmaps("Kompressor Tallinn")}
    },
    "Stockholm": {
        "good": {"name": "Restaurant Pelikan / Tradition", "desc": "Classic Swedish Husmanskost meatballs", "cost": "~320 SEK", "gmaps": gmaps("Restaurant Pelikan Stockholm")},
        "cheap": {"name": "Östermalms Saluhall (Lisaköket)", "desc": "Fresh Toast Skagen & local fish soup", "cost": "~140 SEK (€12)", "gmaps": gmaps("Ostermalms Saluhall Stockholm")}
    },
    "Copenhagen": {
        "good": {"name": "Restaurant Höst / Marv & Ben", "desc": "Award-winning New Nordic dining", "cost": "~450 DKK", "gmaps": gmaps("Restaurant Host Copenhagen")},
        "cheap": {"name": "Torvehallerne (Hallernes Smørrebrød)", "desc": "Traditional Danish open-faced sandwiches & DØP Hot Dog", "cost": "€8-€12", "gmaps": gmaps("Torvehallerne Copenhagen")}
    }
}

# Baseline 22 Days Base Template
base_22_days = [
  {
    "day": 1, "date": "Dec 12 (Sat)", "title_a": "Gateway Arrival & AWD SUV Pickup", "title_b": "Ounasvaara Sunset Forest Walk & Gateway Arrival",
    "location": "Rovaniemi, Finland", "coords": [66.5039, 25.7294], "distance": "10 km (15 mins)",
    "hotel": "Home in Rovaniemi (Airbnb)", "hotelStatus": "confirmed", "bookingRef": "Airbnb (Confirmed)",
    "hotelLinks": [{"name": "Home in Rovaniemi (Airbnb)", "url": "https://www.airbnb.com", "gmaps": gmaps("Rovaniemi Finland")}],
    "food": food_db["Rovaniemi"],
    "activities_a": "Fly SIN -> MUC -> RVN (Arrive 5:15 PM); pick up AWD SUV rental; evening walk in central Rovaniemi; dinner at Nili / Gustav.",
    "activities_b": "Fly SIN -> MUC -> RVN (Arrive 5:15 PM); pick up AWD SUV rental; Ounasvaara Winter Forest Walk overlooking frozen Kemijoki river; dinner at Ravintola Roka Street Bistro.",
    "sched_a": [
      {"time": "17:15 - 18:00", "activity": "Land at RVN Airport, clear baggage claim.", "gmaps": gmaps("Rovaniemi Airport")},
      {"time": "18:00 - 18:30", "activity": "Pick up AWD SUV rental desk.", "gmaps": gmaps("Rovaniemi Airport Hertz")},
      {"time": "19:30 - 21:30", "activity": "Dinner at Restaurant Nili or Ravintola Roka.", "gmaps": gmaps("Restaurant Nili Rovaniemi")}
    ],
    "sched_b": [
      {"time": "17:15 - 18:00", "activity": "Land at RVN Airport, clear baggage claim.", "gmaps": gmaps("Rovaniemi Airport")},
      {"time": "18:00 - 18:30", "activity": "Pick up AWD SUV rental desk.", "gmaps": gmaps("Rovaniemi Airport Hertz")},
      {"time": "18:45 - 19:45", "activity": "Ounasvaara Winter Trail walk to observation tower (Kemijoki river view).", "gmaps": gmaps("Ounasvaara Lookout Tower Rovaniemi", 66.5080, 25.7600)},
      {"time": "20:00 - 21:30", "activity": "Dinner at Ravintola Roka Street Bistro.", "gmaps": gmaps("Ravintola Roka Street Bistro Rovaniemi")}
    ],
    "legs": [{"from": "RVN Airport", "to": "Rovaniemi Center", "dist": "10 km", "time": "15 mins", "route": "E75", "gmaps": gmaps("Rovaniemi Airport to Lordi Square")}],
    "tickets": [{"item": "SUV Rental Day 1", "cost": "~€75/day", "url": "https://www.hertz.fi/"}],
    "trails": [
      {
        "name": "Ounasvaara Winter Forest Trail & Observation Tower Walk",
        "distance": "1.8 km round-trip",
        "duration": "40 mins",
        "elevation": "+45m gentle incline",
        "terrain": "Groomed, well-lit winter snow paths leading to a wooden lookout tower overlooking frozen Kemijoki river.",
        "parkName": "Ounasvaara Outdoor Reserve",
        "parkUrl": "https://www.visitrovaniemi.fi/",
        "trailheadGmaps": gmaps("Ounasvaara Lookout Tower Rovaniemi", 66.5080, 25.7600)
      }
    ],
    "aurora": [{"name": "Arktikum Arboretum Shoreline", "desc": "Dark park along river.", "coords": [66.5078, 25.7258], "gmaps": gmaps("Arktikum Arboretum Rovaniemi", 66.5078, 25.7258)}]
  },
  {
    "day": 2, "date": "Dec 13 (Sun)", "title_a": "Sweden Border Crossing & Torne Valley", "title_b": "Gammelstad UNESCO Church Town Snow Walk & Torne Valley",
    "location": "Harads / Storklinten, Sweden", "coords": [65.8252, 21.6886], "distance": "235 km (2h 45m)",
    "hotel": "Stuga i Storklinten (Boden)", "hotelStatus": "confirmed", "bookingRef": "Booking.com (Confirmed)",
    "food": food_db["Boden"],
    "activities_a": "Drive west through Torne Valley; cross border at Tornio-Haparanda; stop at frozen Kukkolankoski rapids; check into cabin; sauna & dinner.",
    "activities_b": "Drive west through Torne Valley; cross border at Tornio-Haparanda; stop at Kukkolankoski rapids; Gammelstad Church Town UNESCO walking loop (400 medieval cottage village); Storklinten sauna & Empes Gatukök fast food.",
    "sched_a": [
      {"time": "09:00 - 10:30", "activity": "Drive Rovaniemi to Tornio border (125 km).", "gmaps": gmaps("Tornio Border Crossing")},
      {"time": "10:30 - 11:30", "activity": "Stop at Kukkolankoski frozen rapids.", "gmaps": gmaps("Kukkolankoski Rapids")},
      {"time": "14:00 - 15:30", "activity": "Check into Stuga i Storklinten.", "gmaps": gmaps("Storklinten Ski Resort")}
    ],
    "sched_b": [
      {"time": "08:30 - 10:00", "activity": "Drive Rovaniemi to Tornio border (125 km).", "gmaps": gmaps("Tornio Border Crossing")},
      {"time": "10:00 - 11:15", "activity": "Walk Kukkolankoski frozen rapids suspension bridge.", "gmaps": gmaps("Kukkolankoski Rapids")},
      {"time": "11:45 - 13:30", "activity": "Explore Gammelstad Church Town UNESCO medieval walking loop.", "gmaps": gmaps("Gammelstad Church Town Luleå", 65.6458, 22.0289)},
      {"time": "13:30 - 14:15", "activity": "Lunch at Empes Gatukök Boden.", "gmaps": gmaps("Empes Gatukök Boden")},
      {"time": "15:00 - 16:30", "activity": "Check into Stuga i Storklinten & prepare cabin.", "gmaps": gmaps("Storklinten Ski Resort")},
      {"time": "16:30 - 18:30", "activity": "Outdoor Storklinten illuminated ski slopes / toboggan hill & dusk snow walk.", "gmaps": gmaps("Storklinten Slopes", 65.8252, 21.6886)},
      {"time": "18:30 - 20:30", "activity": "Traditional Swedish wood-fired sauna & snow plunge + cabin dinner.", "gmaps": gmaps("Storklinten Sauna")},
      {"time": "21:00 - 00:00", "activity": "Self-drive Aurora Hunt at Storklinten Fell Top (3 mins drive) or Bodträsket Lake (10 mins drive).", "gmaps": gmaps("Storklinten Fell", 65.8252, 21.6886)}
    ],
    "legs": [{"from": "Rovaniemi", "to": "Storklinten", "dist": "235 km", "time": "2h 45m", "route": "E75 & Route 99", "gmaps": gmaps("Rovaniemi to Storklinten")}],
    "tickets": [{"item": "Kukkolankoski Rapids", "cost": "Free", "url": "https://www.kukkolaforsen.se/"}],
    "trails": [
      {
        "name": "Gammelstad Church Town UNESCO Medieval Walking Loop",
        "distance": "1.8 km loop",
        "duration": "45 mins",
        "elevation": "Flat",
        "terrain": "Snow-covered historic cobblestones & wooden pathways among 400 medieval cottage houses.",
        "parkName": "Gammelstad UNESCO Visitor Center",
        "parkUrl": "https://www.gammelstadsviken.se/",
        "trailheadGmaps": gmaps("Gammelstad Church Town Luleå", 65.6458, 22.0289)
      },
      {
        "name": "Kukkolankoski Frozen Rapids Bridge Walk",
        "distance": "0.6 km round-trip",
        "duration": "25 mins",
        "elevation": "Flat",
        "terrain": "Snowy wooden suspension bridge & viewing boardwalk over roaring frozen Torne river rapids.",
        "parkName": "Kukkolaforsen Sweden",
        "parkUrl": "https://www.kukkolaforsen.se/",
        "trailheadGmaps": gmaps("Kukkolankoski Rapids", 65.9600, 24.0300)
      }
    ],
    "aurora": [{"name": "Storklinten Fell Top", "desc": "High vantage point above pine canopy (3 mins drive).", "coords": [65.8252, 21.6886], "gmaps": gmaps("Storklinten Fell", 65.8252, 21.6886)}, {"name": "Bodträsket Lake Shore", "desc": "Dark frozen lake vista (10 mins drive north).", "coords": [65.8800, 21.7200], "gmaps": gmaps("Bodtrasket Lake", 65.8800, 21.7200)}]
  },
  {
    "day": 3, "date": "Dec 14 (Mon)", "title_a": "Zero-Driving Rest & Nature Day", "title_b": "Storklinten Fell-Top Snowshoe Trek & Forest Trail",
    "location": "Harads / Storklinten, Sweden", "coords": [65.8252, 21.6886], "distance": "0 km (0h - Rest Day)",
    "hotel": "Stuga i Storklinten (Boden)", "hotelStatus": "confirmed", "bookingRef": "Booking.com (Confirmed)",
    "food": food_db["Boden"],
    "activities_a": "Arctic wellness & snow day; outdoor snowshoeing / cross-country skiing; wood-fired saunas & cold plunge; night aurora watching.",
    "activities_b": "Storklinten Fell-Top Snowshoe Trek & Forest Trail; Treehotel Harads forest walk; wood-fired saunas & cold plunge; night aurora photo hunt from fell clearings.",
    "sched_a": [
      {"time": "10:30 - 13:00", "activity": "Snowshoeing through pine forests.", "gmaps": gmaps("Storklinten Trails")},
      {"time": "15:00 - 18:00", "activity": "Wood-fired sauna & cold plunge.", "gmaps": gmaps("Storklinten Sauna")},
      {"time": "21:00 - 00:00", "activity": "Night aurora watching.", "gmaps": gmaps("Storklinten Fell")}
    ],
    "sched_b": [
      {"time": "10:00 - 13:00", "activity": "Storklinten Fell-Top Snowshoe Trek / XC skiing (trails right outside cabin door).", "gmaps": gmaps("Storklinten Summit Trail", 65.8252, 21.6886)},
      {"time": "13:30 - 15:30", "activity": "Optional excursion: Harads Treehotel architectural forest walk & lunch at Brittas Pensionat (15 mins drive).", "gmaps": gmaps("Treehotel Harads Sweden", 65.8252, 20.9542)},
      {"time": "16:00 - 18:30", "activity": "Outdoor wood-fired sauna & Arctic snow plunge at Stortklinten.", "gmaps": gmaps("Storklinten Sauna")},
      {"time": "21:00 - 00:00", "activity": "Aurora photo hunt from fell summit clearings (0-500m walk from cabin).", "gmaps": gmaps("Storklinten Fell")}
    ],
    "legs": [{"from": "Cabin", "to": "Trails", "dist": "0 km", "time": "0 mins", "route": "Walk", "gmaps": gmaps("Storklinten Trails")}],
    "tickets": [{"item": "Snowshoe Rental Day", "cost": "~200 SEK", "url": "https://storklinten.se/"}],
    "trails": [
      {
        "name": "Storklinten Fell Summit Snowshoe & Forest Trail",
        "distance": "3.2 km round-trip loop",
        "duration": "1h 45m",
        "elevation": "+180m climb to summit",
        "terrain": "Deep powder snow & groomed forest tracks right outside cabin door. Snowshoes/XC skis required off-piste.",
        "parkName": "Storklinten Outdoor Resort",
        "parkUrl": "https://storklinten.se/",
        "trailheadGmaps": gmaps("Storklinten Summit Trail", 65.8252, 21.6886)
      }
    ],
    "aurora": [{"name": "Storklinten Fell Summit Clearings", "desc": "Right outside cabin door (0-500m walk).", "coords": [65.8252, 21.6886], "gmaps": gmaps("Storklinten Fell")}]
  },
  {
    "day": 4, "date": "Dec 15 (Tue)", "title_a": "ICEHOTEL 37 Opening Week & Sámi Reindeer", "title_b": "Luossavaara Peak Sunrise Viewpoint & ICEHOTEL 37",
    "location": "Jukkasjärvi / Kiruna, Sweden", "coords": [67.8557, 20.2253], "distance": "280 km (3h 30m)",
    "hotel": "Northernlight cabin (Kiruna)", "hotelStatus": "confirmed", "bookingRef": "Booking.com (Confirmed)",
    "food": food_db["Kiruna"],
    "activities_a": "Drive north across Swedish Lapland tundra; tour freshly opened ICEHOTEL 37 hand-carved ice art suites; Icebar drink; Nutti Sámi Siida reindeer feeding.",
    "activities_b": "Luossavaara Peak Sunrise Viewpoint & Kiruna iron mine panorama; ICEHOTEL 37 art suites & Icebar; Nutti Sámi Siida reindeer trek; Spis Mat & Dryck / Empes Gatukök dinner.",
    "sched_a": [
      {"time": "08:30 - 12:00", "activity": "Drive Storklinten to Jukkasjärvi (280 km).", "gmaps": gmaps("Storklinten to Jukkasjarvi")},
      {"time": "12:15 - 14:30", "activity": "Tour ICEHOTEL 37 art suites & Icebar.", "gmaps": gmaps("ICEHOTEL Sweden")},
      {"time": "14:45 - 16:30", "activity": "Nutti Sámi Siida reindeer feeding.", "gmaps": gmaps("Nutti Sami Siida")}
    ],
    "sched_b": [
      {"time": "08:00 - 11:30", "activity": "Drive Storklinten to Kiruna Luossavaara peak trail (270 km).", "gmaps": gmaps("Luossavaara Kiruna", 67.8700, 20.2100)},
      {"time": "11:30 - 12:30", "activity": "Luossavaara Peak summit hike overlooking Kiruna tundra & iron mine.", "gmaps": gmaps("Luossavaara Peak Viewpoint", 67.8700, 20.2100)},
      {"time": "13:00 - 15:15", "activity": "Tour ICEHOTEL 37 art suites & Icebar in Jukkasjärvi.", "gmaps": gmaps("ICEHOTEL Sweden")},
      {"time": "15:30 - 17:00", "activity": "Nutti Sámi Siida reindeer trek & campfire fika.", "gmaps": gmaps("Nutti Sami Siida")},
      {"time": "19:00 - 21:00", "activity": "Dinner at Spis Kiruna or Empes Gatukök.", "gmaps": gmaps("Spis Kiruna")}
    ],
    "legs": [{"from": "Storklinten", "to": "Jukkasjärvi", "dist": "280 km", "time": "3h 30m", "route": "E10", "gmaps": gmaps("Storklinten to Jukkasjarvi")}],
    "tickets": [{"item": "ICEHOTEL Day Ticket", "cost": "~349 SEK", "url": "https://www.icehotel.com/"}, {"item": "Nutti Sámi Siida", "cost": "~220 SEK", "url": "https://nuttisami.se/"}],
    "trails": [
      {
        "name": "Luossavaara Mountain Peak Trail (Kiruna)",
        "distance": "2.4 km round-trip",
        "duration": "1h 00m",
        "elevation": "+120m climb",
        "terrain": "Exposed alpine tundra ridge overlooking Kiruna iron ore mine & Arctic plateau.",
        "parkName": "Kiruna Outdoor Recreation Area",
        "parkUrl": "https://kirunalapland.se/en/",
        "trailheadGmaps": gmaps("Luossavaara Peak Viewpoint", 67.8700, 20.2100)
      }
    ],
    "aurora": [{"name": "Aptasvaara Mountain Lookout", "desc": "15 mins south of Kiruna.", "coords": [67.8100, 20.3500], "gmaps": gmaps("Aptasvaara Mountain", 67.8100, 20.3500)}]
  },
  {
    "day": 5, "date": "Dec 16 (Wed)", "title_a": "Abisko National Park & Aurora Sky Station Night 1", "title_b": "Abisko Canyon Marble Gorge & Frozen Waterfall Trek",
    "location": "Abisko / Björkliden, Sweden", "coords": [68.4064, 18.6811], "distance": "100 km (1h 15m)",
    "hotel": "Aurora View Apt – Walk to Train & Ski (Björkliden)", "hotelStatus": "confirmed", "bookingRef": "Airbnb (Confirmed)",
    "food": food_db["Abisko"],
    "activities_a": "Scenic mountain drive along Lake Torneträsk; explore Abisko Canyon frozen waterfalls; night chairlift ride to mountaintop Aurora Sky Station.",
    "activities_b": "Abisko Canyon Marble Gorge & Frozen Waterfall snow trek; Lake Torneträsk shoreline walk; mountaintop Aurora Sky Station night chairlift.",
    "sched_a": [
      {"time": "10:00 - 11:15", "activity": "Drive Kiruna to Abisko (100 km).", "gmaps": gmaps("Kiruna to Abisko")},
      {"time": "11:30 - 13:30", "activity": "Explore Abisko Canyon waterfalls.", "gmaps": gmaps("Abisko Canyon")},
      {"time": "20:00 - 23:30", "activity": "Aurora Sky Station chairlift ride.", "gmaps": gmaps("Aurora Sky Station Abisko")}
    ],
    "sched_b": [
      {"time": "09:30 - 10:45", "activity": "Scenic E10 mountain drive past Lake Torneträsk (100 km).", "gmaps": gmaps("Lake Tornetrask Scenic Viewpoint")},
      {"time": "11:00 - 13:30", "activity": "Abisko Canyon Marble Gorge & frozen waterfall snow trek.", "gmaps": gmaps("Abisko National Park Canyon", 68.3600, 18.7800)},
      {"time": "14:00 - 15:30", "activity": "Check into Aurora View Apt Björkliden.", "gmaps": gmaps("Bjorkliden Sweden")},
      {"time": "20:00 - 23:30", "activity": "Mountaintop Aurora Sky Station night chairlift ride.", "gmaps": gmaps("Aurora Sky Station Abisko")}
    ],
    "legs": [{"from": "Kiruna", "to": "Björkliden", "dist": "100 km", "time": "1h 15m", "route": "E10", "gmaps": gmaps("Kiruna to Bjorkliden")}],
    "tickets": [{"item": "Aurora Sky Station Chairlift", "cost": "~895 SEK", "url": "https://www.stfturist.se/en/explore/aurora-sky-station/"}],
    "trails": [
      {
        "name": "Abisko Canyon Marble Gorge Trail",
        "distance": "2.0 km round-trip loop",
        "duration": "1h 15m",
        "elevation": "Flat / Slight stair descent",
        "terrain": "Snowy canyon rim wooden boardwalks with handrails, packed snow along Abiskojåkka river gorge & frozen waterfalls.",
        "parkName": "Swedish National Parks - Abisko",
        "parkUrl": "https://www.nationalparksofsweden.se/national-park-page/abisko-national-park/",
        "trailheadGmaps": gmaps("Abisko National Park Canyon", 68.3600, 18.7800)
      }
    ],
    "aurora": [{"name": "Mount Nuolja Sky Station Summit", "desc": "World famous Blue Hole elevation view.", "coords": [68.3614, 18.7208], "gmaps": gmaps("Mount Nuolja Summit", 68.3614, 18.7208)}]
  },
  {
    "day": 6, "date": "Dec 17 (Thu)", "title_a": "Zero-Driving Alpine Tundra & Aurora Blue Hole Night 2", "title_b": "Kårsavagge Frozen Valley Snowmobile & Lapporten Alpine Trek",
    "location": "Abisko / Björkliden, Sweden", "coords": [68.4064, 18.6811], "distance": "0 km (0h - Rest Day)",
    "hotel": "Aurora View Apt – Walk to Train & Ski (Björkliden)", "hotelStatus": "confirmed", "bookingRef": "Booking.com (Confirmed)",
    "food": food_db["Abisko"],
    "activities_a": "Guided alpine snowmobile safari across mountain passes toward Norwegian border (Riksgränsen); Lapporten valley views; night aurora watch.",
    "activities_b": "Guided Kårsavagge Frozen Valley Snowmobile Expedition & Silverfallet frozen waterfall trek; STF Abisko visitor center & Lake Torneträsk night aurora watch.",
    "sched_a": [
      {"time": "10:00 - 13:00", "activity": "3-hour snowmobile safari.", "gmaps": gmaps("Abisko Snowmobile Base")},
      {"time": "20:30 - 23:30", "activity": "Lake Torneträsk aurora watch.", "gmaps": gmaps("Lake Tornetrask Shore")}
    ],
    "sched_b": [
      {"time": "09:30 - 13:30", "activity": "Kårsavagge Frozen Valley snowmobile expedition toward Lapporten U-valley & Riksgränsen.", "gmaps": gmaps("Karsavagge Valley Abisko", 68.3300, 18.6000)},
      {"time": "14:00 - 15:30", "activity": "Warm lunch at Björkliden Hotel Fjället.", "gmaps": gmaps("Hotel Fjallet Bjorkliden")},
      {"time": "15:30 - 17:00", "activity": "Silverfallet (Rakkasjokk) Frozen Waterfall Walk & dawning twilight photo trek down to Lake Torneträsk ice.", "gmaps": gmaps("Silverfallet Waterfall Bjorkliden", 68.4100, 18.6700)},
      {"time": "17:15 - 18:45", "activity": "STF Abisko Turiststation Arctic climate exhibition & cozy fireside fika.", "gmaps": gmaps("STF Abisko Turiststation", 68.3600, 18.7800)},
      {"time": "19:00 - 20:30", "activity": "Panoramic dinner at Hotel Fjället / Abisko Mountain Lodge.", "gmaps": gmaps("Abisko Mountain Lodge", 68.3500, 18.7900)},
      {"time": "20:30 - 23:30", "activity": "Self-drive aurora hunt to Lake Torneträsk beach parking (E10 km 115).", "gmaps": gmaps("Lake Tornetrask Beach Parking E10", 68.3500, 18.8000)}
    ],
    "legs": [{"from": "Björkliden", "to": "Trails", "dist": "0 km", "time": "0 mins", "route": "Snowmobile", "gmaps": gmaps("Bjorkliden Base")}],
    "tickets": [{"item": "Snowmobile Safari (3h)", "cost": "~1,950 SEK", "url": "https://abiskoguesthouse.com/"}],
    "trails": [
      {
        "name": "Silverfallet (Rakkasjokk) Frozen Waterfall Trail",
        "distance": "1.2 km round-trip",
        "duration": "45 mins",
        "elevation": "-40m descent to lake",
        "terrain": "Snowy Birch forest path leading to a multi-tiered frozen waterfall canyon opening onto Lake Torneträsk ice.",
        "parkName": "Björkliden Outdoor Area",
        "parkUrl": "https://bjorkliden.com/en/",
        "trailheadGmaps": gmaps("Silverfallet Waterfall Bjorkliden", 68.4100, 18.6700)
      }
    ],
    "aurora": [{"name": "Lake Torneträsk Beach Layby", "desc": "Wide open vista facing north over lake.", "coords": [68.3500, 18.8000], "gmaps": gmaps("Lake Tornetrask Beach Layby", 68.3500, 18.8000)}]
  },
  {
    "day": 7, "date": "Dec 18 (Fri)", "title_a": "Zero-Driving Husky Safari & Peak Aurora Night 3", "title_b": "Trollsjön (Rissájaure) Canyon Snowshoe & Husky Safari",
    "location": "Abisko / Björkliden, Sweden", "coords": [68.4064, 18.6811], "distance": "0 km (0h - Rest Day)",
    "hotel": "Aurora View Apt – Walk to Train & Ski (Björkliden)", "hotelStatus": "confirmed", "bookingRef": "Airbnb (Confirmed)",
    "food": food_db["Abisko"],
    "activities_a": "Morning 3-hour husky sledding safari through Arctic birch forest; visit Silverfallet frozen waterfall beach; dinner at Abisko Mountain Lodge; night aurora watch.",
    "activities_b": "Morning 3-hour husky sledding safari; Trollsjön (Rissájaure) Canyon Valley snowshoe hike; Silverfallet frozen waterfall beach walk; Abisko Mountain Lodge dinner.",
    "sched_a": [
      {"time": "09:00 - 12:30", "activity": "Husky sledding safari.", "gmaps": gmaps("Visit Abisko Husky Base")},
      {"time": "15:00 - 16:30", "activity": "Silverfallet waterfall beach.", "gmaps": gmaps("Silverfallet Waterfall")},
      {"time": "18:30 - 20:30", "activity": "Abisko Mountain Lodge dinner.", "gmaps": gmaps("Abisko Mountain Lodge")}
    ],
    "sched_b": [
      {"time": "09:00 - 12:00", "activity": "Morning 3-hour husky sledding safari through Arctic birch forest.", "gmaps": gmaps("Visit Abisko Husky Base")},
      {"time": "12:30 - 15:30", "activity": "Trollsjön (Rissájaure) canyon valley snowshoe trek & Silverfallet frozen waterfall beach.", "gmaps": gmaps("Silverfallet Rakkasjokk", 68.4000, 18.6300)},
      {"time": "18:30 - 20:30", "activity": "Gourmet dinner at Abisko Mountain Lodge.", "gmaps": gmaps("Abisko Mountain Lodge")}
    ],
    "legs": [{"from": "Björkliden", "to": "Silverfallet", "dist": "5 km", "time": "8 mins", "route": "E10", "gmaps": gmaps("Bjorkliden to Silverfallet")}],
    "tickets": [{"item": "Husky Safari (3h)", "cost": "~2,500 SEK", "url": "https://visitabisko.com/"}],
    "trails": [
      {
        "name": "Trollsjön (Rissájaure) Canyon Rim Snowshoe Trek",
        "distance": "4.0 km round-trip winter trail",
        "duration": "2h 00m",
        "elevation": "+140m climb",
        "terrain": "Snow-covered glacial U-valley canyon rim along Kärkevagge valley. Firm snowpack & exposed arctic wind conditions. Snowshoes recommended.",
        "parkName": "STF Abisko Mountain Trails",
        "parkUrl": "https://www.swedishtouristassociation.com/",
        "trailheadGmaps": gmaps("Laktatjakka Layby Trailhead", 68.4200, 18.5200)
      }
    ],
    "aurora": [{"name": "Björkliden Overlook Layby", "desc": "Elevated panorama over lake & Lapporten.", "coords": [68.4064, 18.6811], "gmaps": gmaps("Bjorkliden Overlook", 68.4064, 18.6811)}]
  },
  {
    "day": 8, "date": "Dec 19 (Sat)", "title_a": "Finland Re-entry & SnowCastle of Kemi", "title_b": "Bothnian Bay Sea-Ice Trail & SnowCastle of Kemi",
    "location": "Kemi, Finland", "coords": [65.7363, 24.5637], "distance": "340 km (4h 00m)",
    "hotel": "Cozy Apartment by the Sea 2 Rooms (Kemi)", "hotelStatus": "confirmed", "bookingRef": "Booking.com (Confirmed)",
    "food": food_db["Kemi"],
    "activities_a": "Cross-border drive south to Finnish Bothnian coast; cross border at Tornio; check in; explore SnowExperience365 indoor ice castle and ice bar.",
    "activities_b": "Cross-border drive south; Bothnian Bay Sea-Ice Trail walk onto thick frozen sea ice (Free public access); SnowExperience365 ice castle; Sataman Krouvi salmon soup dinner.",
    "sched_a": [
      {"time": "08:30 - 12:30", "activity": "Drive Björkliden to Kemi (340 km).", "gmaps": gmaps("Bjorkliden to Kemi")},
      {"time": "15:30 - 18:00", "activity": "SnowExperience365 ice castle.", "gmaps": gmaps("SnowExperience365 Kemi")}
    ],
    "sched_b": [
      {"time": "08:30 - 12:30", "activity": "Drive Björkliden to Kemi (340 km).", "gmaps": gmaps("Bjorkliden to Kemi")},
      {"time": "14:00 - 15:30", "activity": "Bothnian Bay Sea-Ice Trail walk onto thick frozen gulf sea ice (Free access, no ticket needed).", "gmaps": gmaps("Kemi Inner Harbour Ice Trail", 65.7363, 24.5637)},
      {"time": "16:00 - 18:00", "activity": "Explore SnowExperience365 indoor ice castle & ice bar.", "gmaps": gmaps("SnowExperience365 Kemi")},
      {"time": "18:30 - 20:30", "activity": "Dinner at Sataman Krouvi or Restaurant Lumihiutale.", "gmaps": gmaps("Sataman Krouvi Kemi")}
    ],
    "legs": [{"from": "Björkliden", "to": "Kemi", "dist": "340 km", "time": "4h 00m", "route": "E10 & E4", "gmaps": gmaps("Bjorkliden to Kemi")}],
    "tickets": [{"item": "Sea-Ice Shoreline Trail", "cost": "Free (No Ticket Needed)", "url": "https://experience365.fi/"}, {"item": "SnowExperience365 Ticket", "cost": "€18/pax", "url": "https://experience365.fi/"}],
    "trails": [
      {
        "name": "Bothnian Bay Sea-Ice Shoreline Trail",
        "distance": "2.5 km round-trip ice walk",
        "duration": "1h 00m",
        "elevation": "Flat ocean surface",
        "terrain": "1-meter thick frozen ocean sea-ice pack covered in dry windblown snow. 100% free open public access groomed trail from Kemi Inner Harbour.",
        "parkName": "Kemi Sea-Ice Experience Zone",
        "parkUrl": "https://experience365.fi/",
        "trailheadGmaps": gmaps("Kemi Inner Harbour Ice Trail", 65.7363, 24.5637)
      }
    ],
    "aurora": [{"name": "Inner Harbour Coastal Promenade", "desc": "Dark shoreline facing north over frozen bay.", "coords": [65.7363, 24.5637], "gmaps": gmaps("Kemi Harbour Promenade", 65.7363, 24.5637)}]
  },
  {
    "day": 9, "date": "Dec 20 (Sun)", "title_a": "Sampo Icebreaker Cruise & Sea Ice Floating", "title_b": "Sampo Icebreaker & Ajos Peninsula Ice Ridge Trail",
    "location": "Kemi, Finland", "coords": [65.7363, 24.5637], "distance": "20 km (20m local)",
    "hotel": "Cozy Apartment by the Sea 2 Rooms (Kemi)", "hotelStatus": "confirmed", "bookingRef": "Booking.com (Confirmed)",
    "food": food_db["Kemi"],
    "activities_a": "Official Sampo Icebreaker Cruise: crush sea ice, engine room tour, survival drysuit floating in open sea-ice pool; coastal sauna.",
    "activities_b": "Official Sampo Icebreaker Cruise & drysuit ice float; Ajos Peninsula sunset ice ridge trail walk; coastal sauna & Lumihiutale seafood dinner.",
    "sched_a": [
      {"time": "09:30 - 13:00", "activity": "Sampo Icebreaker Cruise & ice float.", "gmaps": gmaps("Sampo Icebreaker Kemi")},
      {"time": "15:30 - 18:00", "activity": "Coastal sauna session.", "gmaps": gmaps("Kemi Sauna")}
    ],
    "sched_b": [
      {"time": "08:30 - 12:00 / 13:00 - 16:30", "activity": "Official Sampo Icebreaker Cruise: 3.5h sea-ice crush & survival drysuit ocean ice float (Slot 1: 08:30-12:00 or Slot 2: 13:00-16:30).", "gmaps": gmaps("Sampo Icebreaker Kemi")},
      {"time": "13:15 - 14:30", "activity": "Lunch at SnowCastle Lumihiutale Restaurant.", "gmaps": gmaps("Restaurant Lumihiutale Kemi")},
      {"time": "15:00 - 16:30", "activity": "Ajos Peninsula sunset ice ridge trail walk along coastal ice pack.", "gmaps": gmaps("Ajos Harbour Kemi", 65.6700, 24.5500)},
      {"time": "17:00 - 19:00", "activity": "Coastal sauna session.", "gmaps": gmaps("Kemi Sauna")}
    ],
    "legs": [{"from": "Kemi Center", "to": "Ajos Harbour", "dist": "15 km", "time": "20 mins", "route": "Ajos Road", "gmaps": gmaps("Kemi to Ajos Harbour")}],
    "tickets": [{"item": "Sampo Icebreaker Cruise (3.5h)", "cost": "€340/pax", "url": "https://experience365.fi/icebreaker-sampo/"}],
    "aurora": [{"name": "Ajos Harbour Breakwater", "desc": "Unobstructed dark horizon over gulf ice.", "coords": [65.6700, 24.5500], "gmaps": gmaps("Ajos Harbour Kemi", 65.6700, 24.5500)}]
  },
  {
    "day": 10, "date": "Dec 21 (Mon)", "title_a": "Check-in Rantapolku 1 Posio", "title_b": "Korouoma Frozen Waterfalls Canyon 5 km Loop Hike",
    "location": "Posio, Finland", "coords": [66.1089, 28.1633], "distance": "170 km (2h 15m)",
    "hotel": "Idyllic sauna cottage by the lake (Rantapolku 1, Posio)", "hotelStatus": "confirmed", "bookingRef": "Airbnb (Confirmed)",
    "food": food_db["Posio"],
    "activities_a": "Scenic drive east to Posio; stop at S-Market Posio for groceries; check into Airbnb (Rantapolku 1); evening lakeside sauna & quiet aurora watch.",
    "activities_b": "Drive Kemi to Posio; Korouoma Frozen Waterfalls Canyon 5 km loop hike (Koronjää trail past 60m giant blue icefalls & Mammoth Falls); check in at Rantapolku 1 cottage; lakeside sauna.",
    "sched_a": [
      {"time": "10:00 - 12:15", "activity": "Drive Kemi to Posio (170 km).", "gmaps": gmaps("Kemi to Posio")},
      {"time": "14:00 - 15:30", "activity": "Check into Rantapolku 1 Posio.", "gmaps": gmaps("Rantapolku 1 Posio")},
      {"time": "16:00 - 19:00", "activity": "Lakeside wood sauna.", "gmaps": gmaps("Lake Kitkajarvi Posio")}
    ],
    "sched_b": [
      {"time": "08:30 - 10:30", "activity": "Drive Kemi to Korouoma Nature Reserve (140 km).", "gmaps": gmaps("Kemi to Korouoma Canyon")},
      {"time": "10:45 - 13:45", "activity": "Hike Koronjää 5 km loop trail in Korouoma Canyon past 60m frozen icefalls & Mammoth Falls.", "gmaps": gmaps("Koronjää Trailhead Korouoma", 66.1550, 28.1440)},
      {"time": "14:00 - 14:30", "activity": "Campfire sausage lunch at Korouoma lean-to shelter.", "gmaps": gmaps("Korouoma Lean-to Shelter")},
      {"time": "15:00 - 15:30", "activity": "Drive 30 mins to Posio cottage at Rantapolku 1.", "gmaps": gmaps("Rantapolku 1 Posio")},
      {"time": "16:30 - 19:30", "activity": "Lakeside wood sauna & ice hole plunge.", "gmaps": gmaps("Lake Kitkajarvi Posio")}
    ],
    "legs": [{"from": "Kemi", "to": "Korouoma Trailhead", "dist": "140 km", "time": "1h 50m", "route": "Road 81", "gmaps": gmaps("Kemi to Korouoma Canyon Parking")}],
    "tickets": [{"item": "Ice Cleats / Crampons", "cost": "€12/pair", "url": "https://posiolapland.com/"}],
    "trails": [
      {
        "name": "Korouoma Canyon Frozen Waterfalls Trail (Koronjää Loop)",
        "distance": "5.0 km round-trip loop",
        "duration": "2h 30m - 3h 00m",
        "elevation": "-80m descent into gorge / +80m climb out",
        "terrain": "Steep descent via snowy wooden stairways & switchbacks into canyon. Hard-packed snow & glare ice along Korojoki riverbed. Wooden suspension bridge crossing. Ice crampons/microspikes strongly recommended.",
        "parkName": "Metsähallitus Korouoma Nature Reserve",
        "parkUrl": "https://www.nationalparks.fi/korouoma",
        "trailheadGmaps": gmaps("Saukkovaara Parking Korouoma", 66.1492, 27.5258)
      }
    ],
    "aurora": [{"name": "Rantapolku Private Lake Dock", "desc": "Dark horizon over frozen Lake Kitkajärvi.", "coords": [66.1089, 28.1633], "gmaps": gmaps("Rantapolku Posio", 66.1089, 28.1633)}]
  },
  {
    "day": 11, "date": "Dec 22 (Tue)", "title_a": "Riisitunturi National Park World-Class Tykky Trees", "title_b": "Riisitunturi Summit Crown-Snow Tree Circuit + Campfire Feast",
    "location": "Posio, Finland", "coords": [66.1089, 28.1633], "distance": "60 km (50m roundtrip)",
    "hotel": "Idyllic sauna cottage by the lake (Rantapolku 1, Posio)", "hotelStatus": "confirmed", "bookingRef": "Airbnb (Confirmed)",
    "food": food_db["Posio"],
    "activities_a": "Drive to Riisitunturi National Park; 10:30 AM golden twilight snowshoe hike (Riisin rääpäsy 4.3 km trail) among Tykky snow-sculpture trees; campfire lunch.",
    "activities_b": "Riisitunturi Summit Crown Snow-Tree Circuit snowshoe hike; campfire sausage & hot berry tea lunch in open wilderness hut; night aurora photo hunt at summit.",
    "sched_a": [
      {"time": "10:30 - 13:30", "activity": "Snowshoe hike in Riisitunturi.", "gmaps": gmaps("Riisitunturi National Park")},
      {"time": "17:00 - 19:30", "activity": "Lakeside sauna session.", "gmaps": gmaps("Posio Cottage Sauna")}
    ],
    "sched_b": [
      {"time": "09:45 - 10:15", "activity": "Drive 25 mins to Riisitunturi trailhead (30 km).", "gmaps": gmaps("Riisitunturi Trailhead", 66.2167, 28.5667)},
      {"time": "10:30 - 13:30", "activity": "Riisitunturi Summit Crown Snow-Tree Circuit snowshoe trek.", "gmaps": gmaps("Riisitunturi Summit", 66.2167, 28.5667)},
      {"time": "13:30 - 14:30", "activity": "Campfire sausage & hot tea lunch at wilderness hut.", "gmaps": gmaps("Riisitunturi Wilderness Hut")},
      {"time": "17:00 - 19:30", "activity": "Lakeside sauna session.", "gmaps": gmaps("Posio Cottage Sauna")}
    ],
    "legs": [{"from": "Posio Cottage", "to": "Riisitunturi Trailhead", "dist": "30 km", "time": "25 mins", "route": "Road 3470", "gmaps": gmaps("Posio to Riisitunturi")}],
    "tickets": [{"item": "Snowshoe Rental", "cost": "€20/day", "url": "https://posiolapland.com/"}],
    "trails": [
      {
        "name": "Riisitunturi Summit Crown Snow-Tree Loop (Riisin rääpäsy Trail)",
        "distance": "4.3 km round-trip loop",
        "duration": "2h 15m",
        "elevation": "+110m climb to summit",
        "terrain": "Pristine open fell trail past world-famous heavy frost-covered spruce trees ('tykky' snow monsters). Exposed windy summit ridge, open wilderness hut & campfire site.",
        "parkName": "Metsähallitus Riisitunturi National Park",
        "parkUrl": "https://www.nationalparks.fi/riisitunturinp",
        "trailheadGmaps": gmaps("Riisitunturi Trailhead", 66.2167, 28.5667)
      }
    ],
    "aurora": [{"name": "Riisitunturi Park Base Parking", "desc": "Pristine fell skies framed by snow trees.", "coords": [66.2167, 28.5667], "gmaps": gmaps("Riisitunturi Parking", 66.2167, 28.5667)}]
  },
  {
    "day": 12, "date": "Dec 23 (Wed)", "title_a": "Easy 1h Hop to Iso-Syöte Fell", "title_b": "Syöte National Park Crown-Snow Forest Snowshoe Trail",
    "location": "Iso-Syöte, Finland", "coords": [65.6265, 27.6083], "distance": "75 km (55 mins)",
    "hotel": "Hakamajat Cottages", "hotelStatus": "confirmed", "bookingRef": "Booking.com (Confirmed)",
    "food": food_db["Iso-Syöte"],
    "activities_a": "Short 55-minute drive to Iso-Syöte fell summit; check in; afternoon downhill skiing or panoramic fell-top spa; dinner at Restaurant Hilltop.",
    "activities_b": "Drive to Iso-Syöte; Syöte National Park Crown-Snow Forest snowshoe trail trek through ancient spruce canopy; fell summit downhill skiing or spa; Restaurant Hilltop dinner.",
    "sched_a": [
      {"time": "10:30 - 11:30", "activity": "Drive Posio to Iso-Syöte (75 km).", "gmaps": gmaps("Posio to Iso-Syote")},
      {"time": "13:30 - 16:30", "activity": "Downhill skiing or fell-top spa.", "gmaps": gmaps("Iso-Syote Ski Resort")}
    ],
    "sched_b": [
      {"time": "10:00 - 11:00", "activity": "Drive Posio to Iso-Syöte fell summit (75 km).", "gmaps": gmaps("Posio to Iso-Syote")},
      {"time": "11:30 - 13:30", "activity": "Syöte National Park Crown-Snow Forest snowshoe trail trek.", "gmaps": gmaps("Syote National Park Visitor Centre", 65.6265, 27.6083)},
      {"time": "14:00 - 17:00", "activity": "Downhill skiing on Iso-Syöte slopes or panoramic fell-top spa.", "gmaps": gmaps("Iso-Syote Ski Resort")},
      {"time": "19:30 - 21:30", "activity": "Dinner at Restaurant Hilltop Iso-Syöte.", "gmaps": gmaps("Restaurant Hilltop Iso-Syote")}
    ],
    "legs": [{"from": "Posio", "to": "Iso-Syöte Fell Top", "dist": "75 km", "time": "55 mins", "route": "Road 863", "gmaps": gmaps("Posio to Iso-Syote")}],
    "tickets": [{"item": "Iso-Syöte Ski Pass 3h", "cost": "€42/pax", "url": "https://syote.fi/en/"}],
    "trails": [
      {
        "name": "Syöte National Park Crown-Snow Forest Snowshoe Trail",
        "distance": "3.5 km round-trip",
        "duration": "1h 45m",
        "elevation": "+90m climb",
        "terrain": "Ancient spruce forest canopy heavily laden with winter snow crowns. Packed snow trails with deep powder off-piste.",
        "parkName": "Metsähallitus Syöte National Park",
        "parkUrl": "https://www.nationalparks.fi/syotenp",
        "trailheadGmaps": gmaps("Syote National Park Visitor Centre", 65.6265, 27.6083)
      }
    ],
    "aurora": [{"name": "Iso-Syöte Fell Summit Deck", "desc": "Highest elevation in southern Lapland.", "coords": [65.6265, 27.6083], "gmaps": gmaps("Iso-Syote Fell Summit", 65.6265, 27.6083)}]
  },
  {
    "day": 13, "date": "Dec 24 (Thu)", "title_a": "Confirmed Booking: Iso-Syöte Treehouse / Igloo (Christmas Eve)", "title_b": "Pyhitys Fell Panoramic Winter Ridge Hike & Glass Igloo Feast",
    "location": "Iso-Syöte, Finland", "coords": [65.6265, 27.6083], "distance": "0 km (0h - Rest Day)",
    "hotel": "Syöte Igloos / Iso-Syöte Treehouse", "hotelStatus": "confirmed", "bookingRef": "Booking.com (Confirmed)",
    "food": food_db["Iso-Syöte"],
    "activities_a": "Check into confirmed Syöte Treehouse / Igloo; Christmas Eve feast, private fell-top sauna, panoramic glass view of snow-covered spruce canopy.",
    "activities_b": "Pyhitys Fell Panoramic Winter Ridge Hike (360-degree views of southern Lapland); check into Syöte Glass Igloo / Treehouse; Christmas Eve gala feast.",
    "sched_a": [
      {"time": "11:00 - 12:00", "activity": "Move to Syöte Glass Igloo.", "gmaps": gmaps("Syote Igloos")},
      {"time": "18:00 - 21:00", "activity": "Christmas Eve Gala Feast.", "gmaps": gmaps("Hotel Iso-Syote Restaurant")}
    ],
    "sched_b": [
      {"time": "09:30 - 12:00", "activity": "Pyhitys Fell Panoramic Winter Ridge Hike (360-degree winter landscape view).", "gmaps": gmaps("Pyhitys Fell Syote", 65.6500, 27.8000)},
      {"time": "12:30 - 14:00", "activity": "Check into confirmed Syöte Glass Igloo / Treehouse & champagne toast.", "gmaps": gmaps("Syote Igloos")},
      {"time": "14:30 - 17:00", "activity": "Private glass sauna session overlooking fell summit.", "gmaps": gmaps("Syote Igloos Sauna")},
      {"time": "18:00 - 21:00", "activity": "Traditional Finnish Christmas Eve Buffet Feast at Hotel Iso-Syöte.", "gmaps": gmaps("Hotel Iso-Syote Restaurant")}
    ],
    "legs": [{"from": "Iso-Syöte Top", "to": "Syöte Igloos", "dist": "0.5 km", "time": "2 mins", "route": "Fell Road", "gmaps": gmaps("Iso-Syote Top to Igloos")}],
    "tickets": [{"item": "Christmas Eve Gala Buffet", "cost": "€75/pax", "url": "https://hotellisyoete.fi/en/"}],
    "trails": [
      {
        "name": "Pyhitys Fell Panoramic Winter Ridge Hike",
        "distance": "3.0 km round-trip",
        "duration": "1h 30m",
        "elevation": "+130m climb",
        "terrain": "Exposed alpine ridge trail with 360-degree panoramic vista over snow-covered southern Lapland fells.",
        "parkName": "Metsähallitus Syöte National Park",
        "parkUrl": "https://www.nationalparks.fi/syotenp",
        "trailheadGmaps": gmaps("Pyhitys Fell Syote", 65.6500, 27.8000)
      }
    ],
    "aurora": [{"name": "Glass Roof Igloo Bedroom", "desc": "Watch aurora from bed inside heated glass dome.", "coords": [65.6265, 27.6083], "gmaps": gmaps("Syote Igloos", 65.6265, 27.6083)}]
  },
  {
    "day": 14, "date": "Dec 25 (Fri)", "title_a": "Santa Claus Village & VR Express Sleeper Train", "title_b": "Arctic Circle Hiking Area Suspension Bridge Walk & Sleeper Train",
    "location": "En-Route VR Night Train", "coords": [66.5039, 25.7294], "distance": "160 km (2h 00m)",
    "hotel": "VR Santa Claus Express Sleeper Train (9:00 PM)", "hotelStatus": "confirmed", "bookingRef": "VR Train Booking (Confirmed)",
    "food": food_db["Rovaniemi"],
    "activities_a": "Drive to Rovaniemi; explore Santa Claus Village & post office; return AWD SUV at station ($0 drop-off fee); board 9:00 PM VR Sleeper Train.",
    "activities_b": "Drive to Rovaniemi; Arctic Circle Hiking Area (Vikaköngäs suspension bridge walk over roaring frozen rapids); Santa Claus Village; 9:00 PM VR Sleeper Train.",
    "sched_a": [
      {"time": "10:00 - 12:00", "activity": "Drive to Rovaniemi (160 km).", "gmaps": gmaps("Iso-Syote to Rovaniemi")},
      {"time": "12:15 - 16:30", "activity": "Explore Santa Claus Village.", "gmaps": gmaps("Santa Claus Village Rovaniemi")},
      {"time": "21:00", "activity": "Board VR Sleeper Train to Helsinki.", "gmaps": gmaps("Rovaniemi Railway Station")}
    ],
    "sched_b": [
      {"time": "09:30 - 11:30", "activity": "Drive north from Iso-Syöte to Arctic Circle Hiking Area (150 km).", "gmaps": gmaps("Vikakongas Arctic Circle Hiking Area", 66.6500, 26.0500)},
      {"time": "11:30 - 13:30", "activity": "Vikaköngäs suspension bridge walk over roaring frozen rapids & pine forest trail.", "gmaps": gmaps("Vikakongas Suspension Bridge", 66.6500, 26.0500)},
      {"time": "14:00 - 17:00", "activity": "Explore Santa Claus Village: cross Arctic Circle line & main post office.", "gmaps": gmaps("Santa Claus Village Rovaniemi")},
      {"time": "19:00 - 20:00", "activity": "Return AWD SUV rental at Rovaniemi Railway Station.", "gmaps": gmaps("Rovaniemi Railway Station")},
      {"time": "21:00", "activity": "Overnight VR Santa Claus Express Sleeper Train departs for Helsinki.", "gmaps": gmaps("Rovaniemi Railway Station")}
    ],
    "legs": [{"from": "Iso-Syöte", "to": "Vikaköngäs", "dist": "150 km", "time": "1h 50m", "route": "Road 81", "gmaps": gmaps("Iso-Syote to Vikakongas")}],
    "tickets": [{"item": "VR Sleeper Cabin", "cost": "~€210", "url": "https://www.vr.fi/en"}],
    "trails": [
      {
        "name": "Vikaköngäs Suspension Bridge & Rapids Trail (Arctic Circle Hiking Area)",
        "distance": "2.8 km round-trip loop",
        "duration": "1h 15m",
        "elevation": "Flat / Gentle slope",
        "terrain": "Wooden suspension bridge spanning roaring frozen river rapids, leading onto well-groomed pine forest snow trails with lean-to campfire shelters.",
        "parkName": "Metsähallitus Arctic Circle Hiking Area",
        "parkUrl": "https://www.nationalparks.fi/arcticcircle",
        "trailheadGmaps": gmaps("Vikakongas Suspension Bridge", 66.6500, 26.0500)
      }
    ],
    "aurora": [{"name": "Train Cabin Window", "desc": "Night sky passing outside sleeper train window.", "coords": [65.0121, 25.4651], "gmaps": gmaps("Oulu Railway Station", 65.0121, 25.4651)}]
  },
  {
    "day": 15, "date": "Dec 26 (Sat)", "title_a": "Helsinki Architecture & Löyly Waterfront Sauna", "title_b": "Oodi Library, Rock Church & Löyly Baltic Sauna Experience",
    "location": "Helsinki, Finland", "coords": [60.1699, 24.9384], "distance": "0 km (Tram/Walk)",
    "hotel": "Scandic Grand Central Helsinki", "hotelStatus": "confirmed", "bookingRef": "Confirmed (SGD 123)",
    "hotelLinks": [{"name": "Scandic Grand Central Helsinki", "url": "https://www.scandichotels.com/hotels/finland/helsinki/scandic-grand-central-helsinki", "gmaps": gmaps("Scandic Grand Central Helsinki")}],
    "food": food_db["Helsinki"],
    "activities_a": "Arrive Helsinki 9:15 AM via VR train; explore Oodi Central Library & Rock Church; afternoon seaside smoke sauna & Baltic ice dip at Löyly.",
    "activities_b": "Arrive Helsinki 9:15 AM; Oodi Central Library & Töölönlahti Culture Quarter; Rock Church (Temppeliaukion kirkko); lunch at Old Market Hall (Vanha Kauppahalli SOUP+MORE salmon soup); Löyly urban waterfront sauna & Baltic ice plunge; Ateneum & Design District evening walk.",
    "sched_a": [
      {"time": "09:15", "activity": "Arrive Helsinki Central Station via VR Sleeper Train 274.", "gmaps": gmaps("Helsinki Central Station")},
      {"time": "10:00 - 11:30", "activity": "Explore Oodi Central Library & Senate Square.", "gmaps": gmaps("Oodi Library Helsinki")},
      {"time": "12:00 - 13:00", "activity": "Visit Rock Church (Temppeliaukion kirkko carved into granite).", "gmaps": gmaps("Rock Church Helsinki")},
      {"time": "15:00 - 17:30", "activity": "Löyly seaside smoke sauna & ice dip.", "gmaps": gmaps("Löyly Helsinki Sauna")}
    ],
    "sched_b": [
      {"time": "09:15", "activity": "Arrive Helsinki Central Railway Station via VR Sleeper Train 274.", "gmaps": gmaps("Helsinki Central Station")},
      {"time": "10:00 - 11:45", "activity": "Oodi Central Library & Töölönlahti Culture Quarter (3D labs & timber design).", "gmaps": gmaps("Oodi Library Helsinki")},
      {"time": "12:00 - 13:00", "activity": "Tour Rock Church (Temppeliaukion kirkko - granite bedrock church & copper dome).", "gmaps": gmaps("Rock Church Helsinki")},
      {"time": "13:15 - 14:30", "activity": "Lunch at Old Market Hall (Vanha Kauppahalli SOUP+MORE - creamy Finnish salmon soup Lohikeitto €12-€14).", "gmaps": gmaps("Old Market Hall Helsinki")},
      {"time": "15:00 - 17:30", "activity": "Urban waterfront smoke sauna & Baltic sea ice plunge at Löyly Helsinki.", "gmaps": gmaps("Löyly Helsinki Sauna")},
      {"time": "18:30 - 20:30", "activity": "Ateneum Art Museum & Punavuori Design District evening walk.", "gmaps": gmaps("Ateneum Art Museum Helsinki")}
    ],
    "legs": [{"from": "Helsinki Central", "to": "Löyly Sauna", "dist": "3 km", "time": "12 mins", "route": "Tram 6", "gmaps": gmaps("Helsinki Central to Loyly Sauna")}],
    "tickets": [
      {"item": "Oodi Central Library", "cost": "Free (Open 10:00-20:00)", "url": "https://oodihelsinki.fi/en/"},
      {"item": "Rock Church (Temppeliaukion)", "cost": "€8 (Open 10:00-17:00)", "url": "https://www.temppeliaukionkirkko.fi/en/"},
      {"item": "Löyly Sauna 2h Session", "cost": "€23 (Open 13:00-23:00)", "url": "https://www.loylyhelsinki.fi/en/"},
      {"item": "Ateneum Art Museum Ticket", "cost": "€20 (Open 10:00-18:00)", "url": "https://ateneum.fi/en/"}
    ]
  },
  {
    "day": 16, "date": "Dec 27 (Sun)", "title_a": "Baltic Ferry & Tallinn Medieval Old Town Walking Tour", "title_b": "Tallinn UNESCO Old Town Pedestrian Tour & Medieval Banquet",
    "location": "Tallinn, Estonia", "coords": [59.4370, 24.7536], "distance": "0 km (Pedestrian Walk)",
    "hotel": "Rixwell Collection Savoy Boutique Hotel", "hotelStatus": "confirmed", "bookingRef": "Confirmed (SGD 88)",
    "hotelLinks": [{"name": "Rixwell Collection Savoy Boutique Hotel", "url": "https://www.rixwell.com", "gmaps": gmaps("Rixwell Collection Savoy Boutique Hotel, Suur-Karja 17, Tallinn", 59.434959, 24.746586)}],
    "food": food_db["Tallinn"],
    "activities_a": "Morning 2h Megastar ferry across Baltic Sea; explore UNESCO medieval Old Town, Town Hall Christmas Market & Toompea Hill vista.",
    "activities_b": "Morning 2h Megastar ferry to Tallinn; 100% pedestrian walking tour of UNESCO Medieval Old Town: Town Hall Christmas Market, Toompea Castle, Alexander Nevsky Cathedral, Kohtuotsa panoramic lookout & Olde Hansa medieval banquet.",
    "sched_a": [
      {"time": "10:30 - 12:30", "activity": "Megastar Ferry to Tallinn.", "gmaps": gmaps("Tallinn Passenger Port")},
      {"time": "14:00 - 17:30", "activity": "Explore Old Town & Christmas Market.", "gmaps": gmaps("Tallinn Old Town")}
    ],
    "sched_b": [
      {"time": "10:30 - 12:30", "activity": "Megastar Ferry transit across Baltic Sea to Tallinn.", "gmaps": gmaps("Tallinn Passenger Port")},
      {"time": "13:00 - 13:45", "activity": "Check into Rixwell Collection Savoy Boutique Hotel (Suur-Karja 17, Old Town).", "gmaps": gmaps("Rixwell Collection Savoy Boutique Hotel, Suur-Karja 17, Tallinn", 59.434959, 24.746586)},
      {"time": "14:00 - 16:00", "activity": "Town Hall Square (Raekoja plats) Christmas Market & 1422 Raeapteek (Europe's oldest pharmacy).", "gmaps": gmaps("Tallinn Town Hall Square", 59.4373, 24.7451)},
      {"time": "16:00 - 17:45", "activity": "Toompea Hill, Alexander Nevsky Cathedral & Patkuli / Kohtuotsa panoramic city lookouts.", "gmaps": gmaps("Kohtuotsa Viewing Platform Tallinn", 59.4370, 24.7400)},
      {"time": "18:30 - 20:30", "activity": "Medieval Feast at Olde Hansa (15th-century candlelit tavern) / Kompressor Pancake Pub.", "gmaps": gmaps("Olde Hansa Tallinn")}
    ],
    "legs": [{"from": "Tallinn Port", "to": "Rixwell Collection Savoy Boutique Hotel", "dist": "1.6 km", "time": "18-20 mins walk", "route": "Old Town Walk", "gmaps": gmaps("Tallinn Port to Suur-Karja 17 Tallinn")}],
    "tickets": [
      {"item": "Megastar Ferry Ticket", "cost": "~€32 (Dep 10:30 AM)", "url": "https://www.tallinksilja.com/en"},
      {"item": "Raeapteek Oldest Pharmacy", "cost": "Free (Open 10:00-18:00)", "url": "https://raeapteek.ee/en/"},
      {"item": "Olde Hansa Medieval Feast", "cost": "~€30 (Open 11:00-23:00)", "url": "https://www.oldehansa.ee/"},
      {"item": "St. Nicholas Church (Niguliste)", "cost": "€10 (Open 10:00-17:00)", "url": "https://nigulistemuseum.ekm.ee/en/"}
    ]
  },
  {
    "day": 17, "date": "Dec 28 (Mon)", "title_a": "Tallinn Museums & Baltic Queen Overnight Cruise", "title_b": "Lennusadam Seaplane Museum, Kadriorg Palace & Tallink Silja Baltic Queen Cruise to Stockholm",
    "location": "Overnight Cruise (Baltic Sea)", "coords": [59.4450, 24.7600], "distance": "0 km (Ferry Transit)",
    "hotel": "Tallink Silja Line M/S Baltic Queen Overnight Cruise", "hotelStatus": "confirmed", "bookingRef": "Tallink Silja Line (Confirmed)",
    "hotelLinks": [{"name": "Tallink Silja Baltic Queen Cruise", "url": "https://www.tallinksilja.com/en", "gmaps": gmaps("Tallinn D-Terminal")} ],
    "food": food_db["Tallinn"],
    "activities_a": "Morning visit Kadriorg Palace & Art Museum; afternoon Lennusadam Seaplane Museum; 18:00 board Tallink Silja M/S Baltic Queen overnight cruise to Stockholm.",
    "activities_b": "Morning tour Lennusadam Seaplane Harbour Museum (1936 Lembit Submarine); Kadriorg Palace; lunch at Telliskivi F-Hoone; 17:00 check in at Tallinn D-Terminal & 18:00 depart on Tallink Silja M/S Baltic Queen overnight cruise.",
    "sched_a": [
      {"time": "10:00 - 12:00", "activity": "Kadriorg Art Museum & Palace.", "gmaps": gmaps("Kadriorg Palace Tallinn")},
      {"time": "13:00 - 15:30", "activity": "Lennusadam Seaplane Harbour Museum.", "gmaps": gmaps("Seaplane Harbour Tallinn")},
      {"time": "17:00 - 18:00", "activity": "Board Tallink Silja M/S Baltic Queen Overnight Cruise at Tallinn D-Terminal.", "gmaps": gmaps("Tallinn D-Terminal")}
    ],
    "sched_b": [
      {"time": "09:30 - 11:45", "activity": "Tour Lennusadam Seaplane Harbour Museum (Step inside 1936 Lembit Submarine & 1916 hangars).", "gmaps": gmaps("Seaplane Harbour Tallinn", 59.4514, 24.7500)},
      {"time": "12:00 - 13:30", "activity": "Lunch at Telliskivi Creative City (F-Hoone cafe) & Kadriorg Palace grounds.", "gmaps": gmaps("Telliskivi Creative City Tallinn")},
      {"time": "14:00 - 16:30", "activity": "Free time in Tallinn Old Town & coffee at Maiasmokk Cafe.", "gmaps": gmaps("Tallinn Old Town")},
      {"time": "17:00 - 17:45", "activity": "Check in at Tallinn Port D-Terminal for Tallink Silja Line.", "gmaps": gmaps("Tallinn D-Terminal")},
      {"time": "18:00", "activity": "M/S Baltic Queen departs Tallinn. Enjoy sea view cabin, tax-free shopping, buffet & live evening show.", "gmaps": gmaps("Tallinn D-Terminal")}
    ],
    "legs": [{"from": "Old Town", "to": "D-Terminal", "dist": "1.5 km", "time": "10 mins taxi", "route": "Port Transit", "gmaps": gmaps("Tallinn Old Town to D-Terminal")}],
    "tickets": [
      {"item": "Lennusadam Seaplane Museum", "cost": "€15 (Open 10:00-19:00)", "url": "https://meremuseum.ee/lennusadam/en/"},
      {"item": "Kadriorg Palace Museum", "cost": "€12 (Open 10:00-18:00)", "url": "https://kadriorumuuseum.ekm.ee/en/"},
      {"item": "Tallink Silja Cruise Cabin", "cost": "~€140 (Dep 18:00)", "url": "https://www.tallinksilja.com/en"}
    ]
  },
  {
    "day": 18, "date": "Dec 29 (Tue)", "title_a": "Cruise Archipelago Arrival & Stockholm Old Town", "title_b": "Stockholm Archipelago Arrival, Gamla Stan Medieval Quarter & Royal Palace",
    "location": "Stockholm, Sweden", "coords": [59.3293, 18.0686], "distance": "0 km (Metro/Walk)",
    "hotel": "Sheraton Stockholm Hotel", "hotelStatus": "confirmed", "bookingRef": "Marriott Bonvoy (Confirmed)",
    "hotelLinks": [{"name": "Sheraton Stockholm (Marriott)", "url": "https://www.marriott.com/en-us/hotels/stosi-sheraton-stockholm-hotel/overview/", "gmaps": gmaps("Sheraton Stockholm Hotel")}],
    "food": food_db["Stockholm"],
    "activities_a": "Arrive Stockholm 10:30 AM via Baltic Queen cruise; Gamla Stan walking tour, Royal Palace, Stortorget & Nobel Prize Museum.",
    "activities_b": "Sail through Stockholm Archipelago (sunrise views); 10:30 AM arrive Värtahamnen port; check into Sheraton Stockholm Hotel; Gamla Stan medieval walking loop; Royal Palace & Östermalms Saluhall dinner.",
    "sched_a": [
      {"time": "10:30", "activity": "M/S Baltic Queen arrives at Stockholm Värtahamnen Port.", "gmaps": gmaps("Vartahamnen Port Stockholm")},
      {"time": "11:30 - 13:00", "activity": "Check into Sheraton Stockholm Hotel.", "gmaps": gmaps("Sheraton Stockholm Hotel")},
      {"time": "14:00 - 17:00", "activity": "Gamla Stan walking tour & Royal Palace.", "gmaps": gmaps("Gamla Stan Stockholm")}
    ],
    "sched_b": [
      {"time": "08:00 - 10:30", "activity": "Sail through 30,000-island Stockholm Archipelago & breakfast on M/S Baltic Queen.", "gmaps": gmaps("Stockholm Archipelago")},
      {"time": "10:30", "activity": "Disembark at Stockholm Värtahamnen Terminal & 10-min taxi/metro to Sheraton Stockholm Hotel.", "gmaps": gmaps("Sheraton Stockholm Hotel")},
      {"time": "11:30 - 13:30", "activity": "Gamla Stan medieval alleys, Stortorget, Mårten Trotzigs Gränd & Royal Palace (Kungliga Slottet).", "gmaps": gmaps("Royal Palace Stockholm")},
      {"time": "14:00 - 15:30", "activity": "Lunch at Östermalms Saluhall (Lisaköket Toast Skagen & Swedish seafood soup).", "gmaps": gmaps("Ostermalms Saluhall Stockholm")},
      {"time": "16:00 - 18:00", "activity": "Stockholm City Hall (Stadshuset) 18-million gold tile Golden Hall tour.", "gmaps": gmaps("Stockholm City Hall", 59.3275, 18.0544)},
      {"time": "18:30 - 21:00", "activity": "Dinner at Meatballs for the People / Pelikan.", "gmaps": gmaps("Meatballs for the People Stockholm")}
    ],
    "legs": [{"from": "Värtahamnen Port", "to": "Sheraton Hotel", "dist": "4 km", "time": "12 mins taxi/metro", "route": "Port Transit", "gmaps": gmaps("Vartahamnen to Sheraton Stockholm")}],
    "tickets": [
      {"item": "Royal Palace & Treasury", "cost": "190 SEK (Open 10:00-16:00)", "url": "https://www.kungligaslotten.se/english.html"},
      {"item": "Stockholm City Hall Tour", "cost": "140 SEK (Open 08:30-16:00)", "url": "https://stadshuset.stockholm/en/"},
      {"item": "Nobel Prize Museum Ticket", "cost": "140 SEK (Open 11:00-17:00)", "url": "https://nobelprizemuseum.se/en/"}
    ]
  },
  {
    "day": 19, "date": "Dec 30 (Wed)", "title_a": "Stockholm Museum Island Day", "title_b": "Vasa Museum 17th-Century Warship & ABBA Museum / Skansen Cultural Tour",
    "location": "Stockholm, Sweden", "coords": [59.3293, 18.0686], "distance": "0 km (Tram 7)",
    "hotel": "Sheraton Stockholm Hotel", "hotelStatus": "confirmed", "bookingRef": "Marriott Bonvoy (Confirmed)",
    "hotelLinks": [{"name": "Sheraton Stockholm (Marriott)", "url": "https://www.marriott.com/en-us/hotels/stosi-sheraton-stockholm-hotel/overview/", "gmaps": gmaps("Sheraton Stockholm Hotel")}],
    "food": food_db["Stockholm"],
    "activities_a": "Maritime & culture day: tour 17th-century Vasa Museum, explore Djurgården island & Skansen, or visit ABBA The Museum; traditional Swedish dinner.",
    "activities_b": "100% City Museum Day on Djurgården: Vasa Museum (preserved 1628 warship), ABBA The Museum, Nordic Museum (Nordiska Museet) & Skansen Open-Air Museum / Baltic Aquarium.",
    "sched_a": [
      {"time": "09:30 - 12:00", "activity": "Tour Vasa Museum.", "gmaps": gmaps("Vasa Museum Stockholm")},
      {"time": "13:30 - 16:30", "activity": "Visit ABBA The Museum.", "gmaps": gmaps("ABBA The Museum")}
    ],
    "sched_b": [
      {"time": "09:30 - 12:00", "activity": "Tour 17th-century Vasa Museum (Preserved 1628 royal warship with 500+ wooden sculptures).", "gmaps": gmaps("Vasa Museum Stockholm")},
      {"time": "12:15 - 13:30", "activity": "Lunch at Vasa Museum Restaurant / Skansen Terrassen.", "gmaps": gmaps("Vasa Museum Restaurant")},
      {"time": "13:30 - 16:00", "activity": "Visit ABBA The Museum (Sing with holograms) OR Nordic Museum (Nordiska Museet Sami & Swedish culture).", "gmaps": gmaps("ABBA The Museum")},
      {"time": "16:15 - 18:00", "activity": "Explore Skansen Open-Air Museum, glassblowing workshops & Baltic Aquarium.", "gmaps": gmaps("Skansen Stockholm")},
      {"time": "19:00 - 21:30", "activity": "Dinner at Restaurant Tradition (Authentic Husmanskost).", "gmaps": gmaps("Restaurant Tradition Stockholm")}
    ],
    "legs": [{"from": "Sheraton", "to": "Vasa Museum", "dist": "3 km", "time": "10 mins", "route": "Tram 7", "gmaps": gmaps("Sheraton to Vasa Museum")}],
    "tickets": [
      {"item": "Vasa Museum Ticket", "cost": "190 SEK (Open 08:30-17:00)", "url": "https://www.vasamuseet.se/en"},
      {"item": "ABBA The Museum Ticket", "cost": "290 SEK (Open 10:00-18:00)", "url": "https://abbathemuseum.com/en/"},
      {"item": "Nordic Museum Ticket", "cost": "170 SEK (Open 10:00-17:00)", "url": "https://www.nordiskamuseet.se/en"},
      {"item": "Skansen Museum Ticket", "cost": "245 SEK (Open 10:00-15:00)", "url": "https://www.skansen.se/en/"}
    ]
  },
  {
    "day": 20, "date": "Dec 31 (Thu)", "title_a": "High-Speed Train & NYE Tivoli Celebration", "title_b": "SJ High-Speed Train & Copenhagen City Highlights + Tivoli NYE Gala",
    "location": "Copenhagen, Denmark", "coords": [55.6761, 12.5683], "distance": "0 km (Train)",
    "hotel": "Four Points Flex by Sheraton Copenhagen City", "hotelStatus": "confirmed", "bookingRef": "Marriott Bonvoy (Confirmed)",
    "hotelLinks": [{"name": "Four Points Flex Copenhagen", "url": "https://www.marriott.com/en-us/hotels/cphfp-four-points-flex-copenhagen-city/overview/", "gmaps": gmaps("Four Points Flex by Sheraton Copenhagen City")}],
    "food": food_db["Copenhagen"],
    "activities_a": "Morning SJ Train from Stockholm Central to Köpenhamn H (08:22–13:58, 5h 36m; 1 change at Malmö Central 12:53–13:20); check in; New Year's Eve gala dinner & midnight fireworks at Tivoli Gardens.",
    "activities_b": "✅ CONFIRMED: SJ High-Speed Train X 2000 + Öresundståg (08:22–13:58, 1 change at Malmö Central 12:53–13:20) across Öresund Bridge; Rundetaarn spiral ramp view; Nyhavn canal walk; Tivoli Gardens NYE gala dinner & midnight fireworks.",
    "sched_a": [
      {"time": "08:22 - 13:58", "activity": "✅ CONFIRMED: SJ Train (X 2000 + Öresundståg) to Köpenhamn H (1 change at Malmö Central 12:53–13:20).", "gmaps": gmaps("Copenhagen Central Station")},
      {"time": "19:00 - 01:00", "activity": "Tivoli Gardens NYE Gala & Fireworks.", "gmaps": gmaps("Tivoli Gardens Copenhagen")}
    ],
    "sched_b": [
      {"time": "08:22 - 13:58", "activity": "✅ CONFIRMED: SJ X 2000 (Stockholm Central → Malmö Central 08:22–12:53) + Öresundståg (Malmö Central → Köpenhamn H 13:20–13:58 via Öresund Bridge).", "gmaps": gmaps("Copenhagen Central Station")},
      {"time": "14:15 - 14:45", "activity": "Check into Four Points Flex Copenhagen.", "gmaps": gmaps("Four Points Flex by Sheraton Copenhagen City")},
      {"time": "15:00 - 17:00", "activity": "Rundetaarn (Round Tower spiral ramp panoramic view) & Nyhavn waterfront canal walk.", "gmaps": gmaps("Nyhavn Copenhagen", 55.6797, 12.5914)},
      {"time": "19:00 - 23:30", "activity": "New Year's Eve Gala Dinner & winter light illuminations at Tivoli Gardens.", "gmaps": gmaps("Tivoli Gardens Copenhagen")},
      {"time": "00:00 - 01:00", "activity": "Spectacular Midnight Fireworks over Tivoli Gardens.", "gmaps": gmaps("Tivoli Gardens Copenhagen")}
    ],
    "legs": [{"from": "Stockholm", "to": "Copenhagen", "dist": "650 km", "time": "5h 36m", "route": "SJ X 2000 + Öresundståg (Malmö C transfer)", "gmaps": gmaps("Stockholm to Copenhagen Train")}],
    "tickets": [
      {"item": "✅ CONFIRMED: SJ Train (Stockholm C → Köpenhamn H)", "cost": "1,292 SEK (2 Pax, 08:22–13:58)", "url": "https://www.sj.se/en"},
      {"item": "Tivoli NYE Admission & Gala", "cost": "~1,170 DKK (Open 11:00-00:30)", "url": "https://www.tivoli.dk/en"},
      {"item": "Rundetaarn Round Tower", "cost": "40 DKK (Open 10:00-18:00)", "url": "https://www.rundetaarn.dk/en/"}
    ]
  },
  {
    "day": 21, "date": "Jan 01 (Fri)", "title_a": "New Year's Day Copenhagen Palaces & Culture", "title_b": "Rosenborg Castle Crown Jewels, Amalienborg Guard Change & Torvehallerne",
    "location": "Copenhagen, Denmark", "coords": [55.6761, 12.5683], "distance": "0 km (Metro/Walk)",
    "hotel": "Four Points Flex by Sheraton Copenhagen City", "hotelStatus": "confirmed", "bookingRef": "Marriott Bonvoy (Confirmed)",
    "hotelLinks": [{"name": "Four Points Flex Copenhagen", "url": "https://www.marriott.com/en-us/hotels/cphfp-four-points-flex-copenhagen-city/overview/", "gmaps": gmaps("Four Points Flex by Sheraton Copenhagen City")}],
    "food": food_db["Copenhagen"],
    "activities_a": "Relaxed New Year's Day stroll; 12:00 PM Confirmed Lunch at Marchal (1 Michelin Star @ Hotel d'Angleterre); Amalienborg Palace royal guard change & Nyhavn canal walk.",
    "activities_b": "Rosenborg Castle & Danish Crown Jewels tour; 12:00 PM Confirmed Lunch at Marchal (1 Michelin Star @ Hotel d'Angleterre); Amalienborg Palace royal guard changing ceremony & Christiansborg Palace tour.",
    "sched_a": [
      {"time": "10:00 - 11:30", "activity": "Rosenborg Castle & Crown Jewels.", "gmaps": gmaps("Rosenborg Castle Copenhagen")},
      {"time": "12:00 - 14:00", "activity": "⭐ CONFIRMED LUNCH: Marchal (1 Michelin Star @ Hotel d'Angleterre - Smart Casual).", "gmaps": gmaps("Marchal Hotel d'Angleterre Copenhagen")},
      {"time": "14:30 - 16:00", "activity": "Amalienborg Palace Royal Guard Change & Nyhavn canal walk.", "gmaps": gmaps("Amalienborg Palace Copenhagen")}
    ],
    "sched_b": [
      {"time": "10:00 - 11:30", "activity": "Rosenborg Castle 400-year-old Renaissance tour & Danish Crown Jewels vault.", "gmaps": gmaps("Rosenborg Castle Copenhagen", 55.6858, 12.5772)},
      {"time": "12:00 - 14:00", "activity": "⭐ CONFIRMED LUNCH: Marchal (1 Michelin Star @ Hotel d'Angleterre - Smart Casual).", "gmaps": gmaps("Marchal Hotel d'Angleterre Copenhagen")},
      {"time": "14:30 - 16:00", "activity": "Amalienborg Palace Royal Life Guard Changing Ceremony & Nyhavn walk.", "gmaps": gmaps("Amalienborg Palace Copenhagen")},
      {"time": "16:30 - 18:30", "activity": "Christiansborg Palace Royal Reception Rooms & Great Hall tapestries.", "gmaps": gmaps("Christiansborg Palace Copenhagen", 55.6762, 12.5805)}
    ],
    "legs": [{"from": "Marriott", "to": "Rosenborg Castle", "dist": "2.5 km", "time": "10 mins Metro M2", "route": "Metro M2", "gmaps": gmaps("Copenhagen Marriott to Rosenborg Castle")}],
    "tickets": [
      {"item": "✅ CONFIRMED: Marchal Lunch Reservation (12:00 PM)", "cost": "Confirmed (2 Pax)", "url": "https://www.dangleterre.com/dining/marchal"},
      {"item": "Rosenborg Castle & Crown Jewels", "cost": "140 DKK (Open 10:00-16:00)", "url": "https://www.kongeligeslotte.dk/en/rosenborg-castle.html"},
      {"item": "Christiansborg Palace Ticket", "cost": "175 DKK (Open 10:00-17:00)", "url": "https://www.kongeligeslotte.dk/en/christiansborg-palace.html"}
    ]
  },
  {
    "day": 22, "date": "Jan 02 (Sat)", "title_a": "SQ352 Non-stop to Singapore", "title_b": "King's Garden (Kongens Have) Morning Stroll & Flight Home",
    "location": "Flight Home (In Flight)", "coords": [55.6180, 12.6508], "distance": "0 km (Metro)",
    "hotel": "In Flight (Singapore Airlines SQ352)", "hotelStatus": "confirmed", "bookingRef": "Singapore Airlines SQ352 (Confirmed)",
    "food": food_db["Copenhagen"],
    "activities_a": "Morning 13-minute Metro to CPH Airport; depart on Singapore Airlines SQ352 non-stop to Singapore at 12:00 PM (Arrive SIN Jan 03, 7:30 AM).",
    "activities_b": "King's Garden (Kongens Have) morning castle stroll; 13-minute Metro to CPH Airport; depart on Singapore Airlines SQ352 non-stop to Singapore at 12:00 PM.",
    "sched_a": [
      {"time": "09:15 - 09:30", "activity": "Metro to CPH Airport.", "gmaps": gmaps("Copenhagen Airport")},
      {"time": "12:00", "activity": "Flight SQ352 departs CPH to SIN.", "gmaps": gmaps("Copenhagen Airport")}
    ],
    "sched_b": [
      {"time": "08:30 - 09:30", "activity": "King's Garden (Kongens Have) morning stroll around Rosenborg Castle.", "gmaps": gmaps("Kings Garden Copenhagen", 55.6850, 12.5780)},
      {"time": "09:45 - 10:00", "activity": "13-minute Metro M2 ride to Copenhagen Airport (CPH).", "gmaps": gmaps("Copenhagen Airport Metro Station")},
      {"time": "10:15 - 11:30", "activity": "Check in at Singapore Airlines desk & tax refund.", "gmaps": gmaps("Copenhagen Airport Terminal 3")},
      {"time": "12:00", "activity": "Flight SQ352 departs CPH non-stop to Singapore (Arrives SIN Jan 03 at 07:30 AM).", "gmaps": gmaps("Copenhagen Airport")}
    ],
    "legs": [{"from": "King's Garden", "to": "CPH Airport", "dist": "9 km", "time": "13 mins", "route": "Metro M2", "gmaps": gmaps("Kings Garden to CPH Airport")}],
    "tickets": [{"item": "CPH Metro Ticket", "cost": "36 DKK", "url": "https://intl.m.dk/"}],
    "trails": [
      {
        "name": "King's Garden (Kongens Have) Historic Castle Stroll",
        "distance": "1.8 km loop",
        "duration": "35 mins",
        "elevation": "Flat",
        "terrain": "Gravel tree-lined avenues, rose garden paths, and manicured lawns surrounding 17th-century Rosenborg Castle.",
        "parkName": "Kongens Have - The King's Garden Copenhagen",
        "parkUrl": "https://www.kongeligeslotte.dk/en/rosenborg-castle/the-kings-garden.html",
        "trailheadGmaps": gmaps("Kings Garden Copenhagen", 55.6850, 12.5780)
      }
    ]
  }
]

# Supermarket Database by Day
supermarket_db = {
    1: {"name": "S-Market Rovakatu (Central Rovaniemi)", "address": "Rovakatu 26 (400m / 5 mins walk from Airbnb)", "hours": "Sat Dec 12: 07:00 – 22:00", "gmaps": gmaps("S-Market Rovakatu Rovaniemi")},
    2: {"name": "Coop Harads", "address": "Edeforsvägen 55, Harads (15 km / 15 mins drive from cabin)", "hours": "Sun Dec 13: 09:00 – 19:00", "gmaps": gmaps("Coop Harads Sweden")},
    3: {"name": "Coop Harads", "address": "Edeforsvägen 55, Harads (15 km / 15 mins drive)", "hours": "Mon Dec 14: 08:00 – 20:00", "gmaps": gmaps("Coop Harads Sweden")},
    4: {"name": "ICA Supermarket Kiruna", "address": "Österleden 2, Kiruna (2 km / 5 mins drive)", "hours": "Tue Dec 15: 07:00 – 22:00", "gmaps": gmaps("ICA Supermarket Kiruna")},
    5: {"name": "ICA Nära Lapplandia", "address": "Kiruna V (1 km / 3 mins drive from Aurora View Apt)", "hours": "Wed Dec 16: 08:00 – 21:00", "gmaps": gmaps("ICA Nara Kiruna")},
    6: {"name": "Coop Extra Kiruna", "address": "Österleden 8, Kiruna (2 km / 5 mins drive)", "hours": "Thu Dec 17: 07:00 – 22:00", "gmaps": gmaps("Coop Extra Kiruna")},
    7: {"name": "ICA Supermarket Kiruna", "address": "Österleden 2, Kiruna (2 km / 5 mins drive)", "hours": "Fri Dec 18: 07:00 – 22:00", "gmaps": gmaps("ICA Supermarket Kiruna")},
    8: {"name": "K-Citymarket Kemi", "address": "Karjalahdenkatu 7 (900m / 3 mins drive from sea apt)", "hours": "Sat Dec 19: 07:00 – 22:00", "gmaps": gmaps("K-Citymarket Kemi")},
    9: {"name": "S-Market Kemi", "address": "Valtakatu 7, Kemi (900m / 3 mins drive)", "hours": "Sun Dec 20: 09:00 – 21:00", "gmaps": gmaps("S-Market Kemi")},
    10: {"name": "S-Market Posio", "address": "Posiontie 44 (1.2 km / 3 mins drive from Rantapolku 1 cottage)", "hours": "Mon Dec 21: 07:00 – 21:00", "gmaps": gmaps("S-Market Posio")},
    11: {"name": "K-Market Muikku Posio", "address": "Posiontie 40 (1.1 km / 3 mins drive)", "hours": "Tue Dec 22: 08:00 – 20:00", "gmaps": gmaps("K-Market Muikku Posio")},
    12: {"name": "K-Market Iso-Syöte", "address": "Romekievarintie 1, Syöte (3 km down fell)", "hours": "Wed Dec 23: 09:00 – 19:00", "gmaps": gmaps("K-Market Iso-Syote")},
    13: {"name": "K-Market Iso-Syöte", "address": "Romekievarintie 1 (2 km from Igloos)", "hours": "🎄 Thu Dec 24 (Christmas Eve): 08:00 – 14:00 (Short Holiday Hours! Stock up early!)", "gmaps": gmaps("K-Market Iso-Syote")},
    14: {"name": "S-Market Rovaniemi Railway Station", "address": "Rovaniemi Railway Station hall", "hours": "🎄 Fri Dec 25 (Christmas Day): 10:00 – 18:00 (Station Market Open)", "gmaps": gmaps("S-Market Rovaniemi Railway Station")},
    15: {"name": "S-Market Helsinki Central Station (Kluuvi)", "address": "Helsinki Station / Kluuvi basement (2 mins walk from Scandic)", "hours": "🎁 Sat Dec 26 (Boxing Day): 09:00 – 22:00", "gmaps": gmaps("S-Market Helsinki Central Station")},
    16: {"name": "Rimi Express Old Town Tallinn", "address": "Aia 7, Tallinn Old Town (~500m / 6 mins walk from hotel)", "hours": "Sun Dec 27: 08:00 – 22:00", "gmaps": gmaps("Rimi Express Old Town Tallinn")},
    17: {"name": "Rimi Express D-Terminal Tallinn", "address": "Lootsi 8, Tallinn D-Terminal (200m before boarding)", "hours": "Mon Dec 28: 08:00 – 21:00", "gmaps": gmaps("Rimi Express D-Terminal Tallinn")},
    18: {"name": "Coop Centralstationen Stockholm", "address": "Stockholm Central lower concourse (250m / 3 mins walk from Sheraton)", "hours": "Tue Dec 29: 06:00 – 23:00", "gmaps": gmaps("Coop Centralstationen Stockholm")},
    19: {"name": "Hemköp Stockholm City", "address": "Klarabergsgatan 50 (400m / 5 mins walk from Sheraton)", "hours": "Wed Dec 30: 07:00 – 22:00", "gmaps": gmaps("Hemkop Stockholm City")},
    20: {"name": "Lidl Vesterbrogade Copenhagen", "address": "Vesterbrogade 27 (250m / 3 mins walk from Four Points Flex)", "hours": "🎉 Thu Dec 31 (New Year's Eve): 07:00 – 15:00 (Early NYE Closing! Stock up early!)", "gmaps": gmaps("Lidl Vesterbrogade Copenhagen")},
    21: {"name": "7-Eleven Copenhagen Central Station", "address": "Copenhagen Central Station (300m / 4 mins walk)", "hours": "🎆 Fri Jan 01 (New Year's Day): Open 24 Hours (7-Eleven / Station Market)", "gmaps": gmaps("7-Eleven Copenhagen Central Station")},
    22: {"name": "7-Eleven / Lagkagehuset CPH Airport Terminal 3", "address": "CPH Airport Terminal 3", "hours": "Sat Jan 02: 05:00 – 22:00", "gmaps": gmaps("CPH Airport Terminal 3")}
}

# Generate 22 full days for Route A and Route B
days_route_a = []
days_route_b = []

for item in base_22_days:
    # Route A day object
    da = {
        "day": item["day"], "date": item["date"], "title": item["title_a"], "location": item["location"],
        "coords": item["coords"], "gmaps": gmaps(item["title_a"] + " " + item["location"], item["coords"][0], item["coords"][1]),
        "distance": item["distance"], "hotel": item["hotel"], "hotelStatus": item["hotelStatus"], "bookingRef": item["bookingRef"],
        "hotelLinks": item.get("hotelLinks", []), "foodGuide": item["food"], "activities": item["activities_a"],
        "scheduleNotes": item["title_a"], "tags": ["Route A Baseline"], "hourlySchedule": item["sched_a"],
        "drivingLegs": item["legs"], "ticketCosts": item.get("tickets", []), "auroraSpots": item.get("aurora", []), "trails": item.get("trails", []),
        "supermarket": supermarket_db.get(item["day"], {})
    }
    days_route_a.append(da)

    # Route B day object
    db = {
        "day": item["day"], "date": item["date"], "title": item["title_b"], "location": item["location"],
        "coords": item["coords"], "gmaps": gmaps(item["title_b"] + " " + item["location"], item["coords"][0], item["coords"][1]),
        "distance": item["distance"], "hotel": item["hotel"], "hotelStatus": item["hotelStatus"], "bookingRef": item["bookingRef"],
        "hotelLinks": item.get("hotelLinks", []), "foodGuide": item["food"], "activities": item["activities_b"],
        "scheduleNotes": "Route B High-Action Upgrade: " + item["title_b"], "tags": ["Route B High-Action", "Nature Walk", "Local Food"],
        "hourlySchedule": item["sched_b"], "drivingLegs": item["legs"], "ticketCosts": item.get("tickets", []),
        "auroraSpots": item.get("aurora", []), "trails": item.get("trails", []),
        "supermarket": supermarket_db.get(item["day"], {})
    }
    days_route_b.append(db)


def build_route_c(days_b):
    """Build Plan C: Maximize Abisko (Dec 16-19) & Inari (Dec 20-22) via Muonio (Dec 19), drop hard loops, and track real bookings."""
    days_c = copy.deepcopy(days_b)
    by_day = {d["day"]: d for d in days_c}

    # Day 4 (Dec 15 - Kiruna): Drop Luossavaara hike to save energy for night aurora
    d4 = by_day[4]
    d4["title"] = "ICEHOTEL 37 & Sámi Reindeer (Zero Heavy Hikes)"
    d4["activities"] = "Drive Harads to Jukkasjärvi (280 km); tour ICEHOTEL 37 & Nutti Sámi Siida (skip Luossavaara 2.4 km hike); Aptasvaara drive-up aurora watch."
    d4["trails"] = []
    d4["hourlySchedule"] = [
        {"time": "08:30 - 12:00", "activity": "Drive Storklinten to Jukkasjärvi (280 km, ~3h 30m–4h).", "gmaps": gmaps("Storklinten to Jukkasjarvi")},
        {"time": "12:15 - 14:30", "activity": "Tour ICEHOTEL 37 hand-carved art suites & Icebar.", "gmaps": gmaps("ICEHOTEL Sweden")},
        {"time": "14:45 - 16:30", "activity": "Nutti Sámi Siida reindeer feeding & campfire fika (flat walk).", "gmaps": gmaps("Nutti Sami Siida")},
        {"time": "19:00 - 21:00", "activity": "Dinner at Spis Kiruna or Empes Gatukök.", "gmaps": gmaps("Spis Kiruna")},
        {"time": "21:30 - 00:30", "activity": "Drive-up aurora hunt at Aptasvaara Mountain Lookout (15 mins from Kiruna).", "gmaps": gmaps("Aptasvaara Mountain", 67.8100, 20.3500)}
    ]
    d4["tags"] = ["Plan C", "Aurora Oval", "Zero Heavy Loops", "Confirmed Hotel"]

    # Day 5 (Dec 16 - Kiruna Husky PAID -> Abisko Night 1): Arctic Dogsled Adventure + Aurora Sky Station
    d5 = by_day[5]
    d5["title"] = "Kiruna Alaskan Husky Musher & Aurora Sky Station Night 1"
    d5["activities"] = "09:00–13:30 CONFIRMED Arctic Dogsled Adventure (Musher for a day @ Timmerstigen 7, Kiruna); scenic E10 drive to Björkliden (100 km); night chairlift to Aurora Sky Station."
    d5["trails"] = []
    d5["hourlySchedule"] = [
        {"time": "08:45 - 13:30", "activity": "CONFIRMED: Arctic Dogsled Adventure AB — Musher for a day with Alaskan Huskies (Timmerstigen 7, Kiruna; arrive by yourself, look for minibus with two big dog eyes).", "gmaps": gmaps("Timmerstigen 7, 981 92 Kiruna, Sweden")},
        {"time": "13:45 - 15:00", "activity": "Drive Kiruna → Björkliden / Abisko along Lake Torneträsk (100 km, ~1h 15m).", "gmaps": gmaps("Kiruna to Bjorkliden")},
        {"time": "15:00 - 18:30", "activity": "Check into Aurora View Apt Björkliden & rest before late aurora night.", "gmaps": gmaps("Bjorkliden Sweden")},
        {"time": "20:00 - 23:30", "activity": "Mountaintop Aurora Sky Station night chairlift (zero hiking).", "gmaps": gmaps("Aurora Sky Station Abisko")}
    ]
    d5["ticketCosts"] = [
        {"item": "Arctic Dogsled Adventure (Booking ID: XZTA-141226, 09:00–13:30)", "cost": "SEK 5,400 (PAID)", "url": "https://www.arcticdogsled.com/", "booked": True},
        {"item": "🔖 Bookmark to Revisit: STF Aurora Sky Station Night Visit (worth it vs self-drive?)", "cost": "~895 SEK", "url": "https://book.swedishtouristassociation.com/en/to-do/a2846678/abisko-stf-aurora-sky-station-night-visit/showdetails?_gl=1*1t3ad4v*_up*MQ..*_ga*MTQ4OTk4NTUwNS4xNzk3MjIzNDQ2*_ga_DPPWT4KB33*czE3OTcyMjM0NDUkbzEkZzAkdDE3OTcyMjM0NTEkajU0JGwwJGgyMTQ3MzMzMzc.#googtrans(en)", "booked": False}
    ]
    d5["decisionBookmark"] = {
        "title": "Abisko STF Aurora Sky Station Night Visit — Revisit If Worth It",
        "note": "Saved to revisit closer to Dec 16: check live cloud cover at Mount Nuolja summit & compare vs free E10 Lake Torneträsk self-drive aurora spots (especially after 09:00–13:30 Kiruna Huskies).",
        "url": "https://book.swedishtouristassociation.com/en/to-do/a2846678/abisko-stf-aurora-sky-station-night-visit/showdetails?_gl=1*1t3ad4v*_up*MQ..*_ga*MTQ4OTk4NTUwNS4xNzk3MjIzNDQ2*_ga_DPPWT4KB33*czE3OTcyMjM0NDUkbzEkZzAkdDE3OTcyMjM0NTEkajU0JGwwJGgyMTQ3MzMzMzc.#googtrans(en)"
    }
    d5["tags"] = ["Plan C", "✅ Husky Paid", "Abisko Blue Hole", "🔖 Sky Station Bookmark", "Confirmed Hotel"]

    # Day 6 (Dec 17 - Abisko Night 2): Recovery & E10 drive-up aurora (snowmobile is on Dec 18!)
    d6 = by_day[6]
    d6["title"] = "Abisko Rest Day, Canyon Peek & Torneträsk Aurora Night 2"
    d6["activities"] = "Sleep-in recovery morning after Sky Station; short 15-min Abisko Canyon boardwalk peek & STF Abisko fireside fika (no hard loops); E10 Lake Torneträsk aurora chase."
    d6["trails"] = []
    d6["hourlySchedule"] = [
        {"time": "10:00 - 12:00", "activity": "Sleep in / relaxed morning at Aurora View Apt overlooking Lake Torneträsk.", "gmaps": gmaps("Bjorkliden Sweden")},
        {"time": "12:30 - 14:30", "activity": "Short 15-min Abisko Canyon boardwalk peek & warm fika at STF Abisko Turiststation.", "gmaps": gmaps("STF Abisko Turiststation", 68.3600, 18.7800)},
        {"time": "19:00 - 20:30", "activity": "Dinner at Hotel Fjället or Abisko Mountain Lodge.", "gmaps": gmaps("Abisko Mountain Lodge", 68.3500, 18.7900)},
        {"time": "21:00 - 01:00", "activity": "Self-drive aurora chase to E10 Lake Torneträsk beach laybys (drive east if Björkliden is cloudy).", "gmaps": gmaps("Lake Tornetrask Beach Parking E10", 68.3500, 18.8000)}
    ]
    d6["ticketCosts"] = []
    d6["tags"] = ["Plan C", "Abisko Blue Hole", "Recovery Day", "Confirmed Hotel"]

    # Day 7 (Dec 18 - Abisko Night 3): CONFIRMED Visit Abisko Snowmobile Adventure (13:30)
    d7 = by_day[7]
    d7["title"] = "Visit Abisko Snowmobile Adventure (13:30) & Peak Aurora Night 3"
    d7["activities"] = "Relaxed morning; 13:30 CONFIRMED Visit Abisko Snowmobile Adventure (Drive your own @ Karvens väg 18, Abisko); Abisko Mountain Lodge dinner; Peak Aurora Night 3."
    d7["trails"] = []
    d7["hourlySchedule"] = [
        {"time": "09:30 - 12:30", "activity": "Relaxed morning in Björkliden / scenic E10 viewpoints (bring regular driver's license for snowmobile!).", "gmaps": gmaps("Bjorkliden Overlook", 68.4064, 18.6811)},
        {"time": "13:15 - 16:30", "activity": "CONFIRMED: Visit Abisko Snowmobile Adventure (Drive your own — arrive 15 mins early @ Karvens väg 18, Abisko).", "gmaps": gmaps("Karvens vag 18, 981 07 Abisko, Sweden")},
        {"time": "18:30 - 20:30", "activity": "Dinner at Abisko Mountain Lodge.", "gmaps": gmaps("Abisko Mountain Lodge")},
        {"time": "21:00 - 01:00", "activity": "Peak Abisko Aurora Night 3 along E10 Lake Torneträsk / Kaisepakte clearings.", "gmaps": gmaps("Bjorkliden Overlook", 68.4064, 18.6811)}
    ]
    d7["ticketCosts"] = [
        {"item": "Visit Abisko Snowmobile Adventure (Order: RB70GW0, 13:30)", "cost": "SEK 4,600 (PAID)", "url": "https://visitabisko.com/", "booked": True}
    ]
    d7["tags"] = ["Plan C", "✅ Snowmobile Paid", "Abisko Blue Hole", "Confirmed Hotel"]

    # Day 8 (Dec 19 - ACTUAL: Abisko -> Crow Creek Cabins, Inari)
    d8 = by_day[8]
    d8["title"] = "Abisko → Crow Creek Cabins (Inari)"
    d8["location"] = "Inari, Finland"
    d8["coords"] = [68.91252, 27.01446]
    d8["gmaps"] = gmaps("Crow Creek Cabins, Sarviniementie 23, 99870 Inari, Finland", 68.91252, 27.01446)
    d8["distance"] = "~555 km (8h – 9h winter drive)"
    d8["hotel"] = "Crow Creek Cabins (Inari)"
    d8["hotelStatus"] = "confirmed"
    d8["bookingRef"] = "Confirmed & Stayed (Replaced Motel SEO Muonio)"
    d8["hotelLinks"] = [
        {"name": "Crow Creek Cabins (GPS)", "url": gmaps("Crow Creek Cabins, Sarviniementie 23, 99870 Inari, Finland", 68.91252, 27.01446), "gmaps": gmaps("Crow Creek Cabins, Sarviniementie 23, 99870 Inari, Finland", 68.91252, 27.01446)}
    ]
    d8["customBookingCard"] = {
        "name": "Crow Creek Cabins (Inari)",
        "status": "confirmed",
        "badge": "✅ STAYED",
        "agency": "Cabin Stay in Inari Village (Replaced Motel SEO Muonio)",
        "dates": "Check-in Sat, Dec 19 → Check-out Sun, Dec 20 (1 Night)",
        "address": "Sarviniementie 23, 99870 Inari, Finland",
        "action": "Completed! Positioned in Inari village for Sunday's Kirkenes King Crab Safari day trip."
    }
    d8["foodGuide"] = food_db["Inari"]
    d8["activities"] = "Drove from Abisko across Lapland to Inari (~555 km, 8–9h winter drive); checked into Crow Creek Cabins (Sarviniementie 23) to rest up before Sunday's Kirkenes King Crab Safari."
    d8["scheduleNotes"] = "Plan C Actual: Drove Abisko → Inari & rested at Crow Creek Cabins"
    d8["trails"] = []
    d8["hourlySchedule"] = [
        {"time": "08:30 - 18:00", "activity": "Drive Björkliden/Abisko → Kiruna → Karesuando → Hetta → Inari (~555 km, 8–9h winter drive; +1h timezone into Finland).", "gmaps": gmaps("Abisko to Inari Finland")},
        {"time": "18:00 - 19:30", "activity": "Check into Crow Creek Cabins (Sarviniementie 23, Inari) & rest after the long Arctic drive.", "gmaps": gmaps("Crow Creek Cabins, Sarviniementie 23, 99870 Inari, Finland", 68.91252, 27.01446)},
        {"time": "19:30 - 21:00", "activity": "Dinner in Inari village / cabin.", "gmaps": gmaps("Inari Finland")},
        {"time": "21:30 - 00:00", "activity": "Dark-sky aurora watch around Inari / Lake Inari.", "gmaps": gmaps("Lake Inari Shoreline", 68.9080, 27.0500)}
    ]
    d8["drivingLegs"] = [
        {"from": "Abisko / Björkliden", "to": "Crow Creek Cabins (Inari)", "dist": "~555 km", "time": "8h – 9h", "route": "E10 / Karesuando / Route 93 & 955", "gmaps": gmaps("Abisko to Inari Finland")}
    ]
    d8["ticketCosts"] = []
    d8["auroraSpots"] = [
        {"name": "Lake Inari / Crow Creek Surroundings", "desc": "Dark Arctic forest and frozen Lake Inari shoreline around Inari village.", "coords": [68.9080, 27.0500], "gmaps": gmaps("Lake Inari Shoreline", 68.9080, 27.0500)}
    ]
    d8["supermarket"] = {"name": "K-Market Inari", "address": "Inarintie 40, 99870 Inari", "hours": "Sat Dec 19: 08:00 – 21:00", "gmaps": gmaps("K-Market Inari")}
    d8["tags"] = ["Plan C", "✅ Completed", "Crow Creek Cabins", "Inari Base"]

    # Day 9 (Dec 20 - ACTUAL: Kirkenes King Crab Safari, Town Center, Russian Border & Norway Shopping -> Gold Digger's Timber)
    d9 = by_day[9]
    d9["title"] = "Kirkenes King Crab Safari, Russian Border & Shopping → Gold Digger's Timber"
    d9["location"] = "Kirkenes, Norway (Day Trip) → Inari / Ivalo, Finland"
    d9["coords"] = [69.6768, 29.9040]
    d9["gmaps"] = gmaps("Snowhotel Kirkenes, Sandnesdalen 14, 9910 Bjornevatn, Norway", 69.6768, 29.9040)
    d9["distance"] = "~465 km roundtrip (~7h total driving)"
    d9["hotel"] = "Gold Digger's Timber (2BR Apt w/ Sauna, Ivalo/Inari)"
    d9["hotelStatus"] = "confirmed"
    d9["bookingRef"] = "Booking.com Conf: 5368.535.529 (Confirmed — Night 1 of 2)"
    d9["hotelLinks"] = [
        {"name": "Gold Digger's Timber (GPS)", "url": gmaps("250 Henrikintie A1, 99800 Inari, Finland", 68.68067, 27.59548), "gmaps": gmaps("250 Henrikintie A1, 99800 Inari, Finland", 68.68067, 27.59548)}
    ]
    d9["customBookingCard"] = {
        "name": "Gold Digger's Timber (Two-Bedroom Apartment w/ Sauna)",
        "status": "confirmed",
        "badge": "✅ STAYED / NIGHT 1",
        "agency": "Booking.com • Conf: 5368.535.529",
        "dates": "Check-in Sun, Dec 20 (16:00–00:00) → Check-out Tue, Dec 22 (06:00–11:00) (2 Nights)",
        "address": "250 Henrikintie A1, 99800 Inari (Kuusisaari / Ivalo), Finland"
    }
    d9["foodGuide"] = food_db["Inari"]
    d9["activities"] = "Day trip from Crow Creek Cabins (Inari) to Kirkenes, Norway: Snowhotel Kirkenes King Crab Safari (Låven Restaurant), Kirkenes town center, Norway–Russia border (Storskog), and Norwegian supermarket shopping before driving back south to Gold Digger's Timber."
    d9["scheduleNotes"] = "Plan C Actual: Kirkenes Norway Day Trip (King Crab + Town Center + Russian Border + Supermarket) → Gold Digger's Timber"
    d9["trails"] = []
    d9["hourlySchedule"] = [
        {"time": "09:00 FI - 12:00 NO", "activity": "Drive Crow Creek Cabins (Inari) → Kaamanen → Näätämö (fuel) → Snowhotel Kirkenes (~200 km, ~3–3.5h; +1h timezone gain into Norway).", "gmaps": gmaps("Snowhotel Kirkenes, Sandnesdalen 14, 9910 Bjornevatn, Norway", 69.6768, 29.9040)},
        {"time": "13:15 - 16:15 NO", "activity": "COMPLETED: Snowhotel Kirkenes King Crab Safari (meet at Låven Restaurant, Sandnesdalen 14 — frozen fjord snowmobile sled & fresh king crab feast).", "gmaps": gmaps("Snowhotel Kirkenes, Sandnesdalen 14, 9910 Bjornevatn, Norway", 69.6768, 29.9040)},
        {"time": "16:15 - 17:45 NO", "activity": "Explore Kirkenes Town Center, visit the Norway–Russia Border (Storskog E105), and shop at Norwegian supermarkets (Kiwi Kirkenes / Rema 1000 Hesseng).", "gmaps": gmaps("Storskog Border Station Norway", 69.6578, 30.2058)},
        {"time": "17:45 NO - 22:15 FI", "activity": "Drive Kirkenes → Näätämö → Inari → Gold Digger's Timber (250 Henrikintie A1, ~235 km, ~3.5–4h; -1h timezone back to Finland) & check in.", "gmaps": gmaps("250 Henrikintie A1, 99800 Inari, Finland", 68.68067, 27.59548)}
    ]
    d9["drivingLegs"] = [
        {"from": "Crow Creek Cabins (Inari)", "to": "Snowhotel Kirkenes (Låven Restaurant)", "dist": "~200 km", "time": "3h – 3h 30m (+1h gain)", "route": "E75 / Kaamanen / Route 971 / E6", "gmaps": gmaps("Inari to Snowhotel Kirkenes")},
        {"from": "Snowhotel Kirkenes", "to": "Storskog (Russian Border) & Kirkenes Center", "dist": "~30 km", "time": "30–40 mins local", "route": "E105 / Kirkenes", "gmaps": gmaps("Storskog Border Station Norway", 69.6578, 30.2058)},
        {"from": "Kirkenes, Norway", "to": "Gold Digger's Timber (Ivalo/Kuusisaari)", "dist": "~235 km", "time": "3h 30m – 4h (-1h loss)", "route": "E6 / Route 971 / E75", "gmaps": gmaps("Kirkenes to Ivalo Finland")}
    ]
    d9["ticketCosts"] = [
        {"item": "Snowhotel Kirkenes King Crab Safari (Låven Restaurant)", "cost": "NOK 3,475/pax (~3h)", "url": "https://www.snowresortkirkenes.com/", "booked": True}
    ]
    d9["auroraSpots"] = [
        {"name": "Lake Inari / Route 971 Return Horizon", "desc": "Zero city glare across northern Lapland & frozen Lake Inari on the drive back.", "coords": [68.9080, 27.0500], "gmaps": gmaps("Lake Inari Shoreline", 68.9080, 27.0500)}
    ]
    d9["supermarket"] = {"name": "Kiwi Kirkenes / Rema 1000 Hesseng (Norway)", "address": "Hans Væggers vei 20, 9901 Kirkenes / E. K. Andersons vei 1, Hesseng", "hours": "Sun Dec 20: Kirkenes Norway Shopping Stop", "gmaps": gmaps("Kiwi Kirkenes", 69.7248, 30.0698)}
    d9["tags"] = ["Plan C", "✅ Completed", "Kirkenes King Crab", "Russian Border", "Norway Shopping"]

    # Day 10 (Dec 21 - Inari Night 2 - CONFIRMED HOTEL, ICE FISHING TO BOOK!)
    d10 = by_day[10]
    d10["title"] = "Inari Full Day: Lake Inari Ice Fishing, Siida & Aurora Night 2"
    d10["location"] = "Inari / Ivalo, Finland"
    d10["coords"] = [68.9060, 27.0275]
    d10["gmaps"] = gmaps("Inari Finland", 68.9060, 27.0275)
    d10["distance"] = "~75 km local (Ivalo ↔ Inari village)"
    d10["hotel"] = "Gold Digger's Timber (Confirmed — Night 2 of 2)"
    d10["hotelStatus"] = "confirmed"
    d10["bookingRef"] = "Booking.com Conf: 5368.535.529 — ⚠️ Book Lake Inari Ice Fishing Slot"
    d10["hotelLinks"] = [
        {"name": "Gold Digger's Timber (GPS)", "url": gmaps("250 Henrikintie A1, 99800 Inari, Finland", 68.68067, 27.59548), "gmaps": gmaps("250 Henrikintie A1, 99800 Inari, Finland", 68.68067, 27.59548)}
    ]
    d10["customBookingCard"] = {
        "name": "Gold Digger's Timber (Night 2 of 2)",
        "status": "confirmed",
        "badge": "✅ CONFIRMED",
        "agency": "Booking.com • Conf: 5368.535.529",
        "dates": "Check-in Sun, Dec 20 → Check-out Tue, Dec 22 (Night 2)",
        "address": "250 Henrikintie A1, 99800 Inari (Kuusisaari / Ivalo), Finland • Tel: +358 44 2087194"
    }
    d10["foodGuide"] = food_db["Inari"]
    d10["activities"] = "Day trip ~35 mins north to Inari village: guided Lake Inari Snowmobile-Sleigh Ice Fishing (open-fire soup lunch); Siida Sámi Museum & Sajos indoors; Restaurant Aanaar dinner; Aurora Night 2."
    d10["scheduleNotes"] = "Plan C: Lake Inari ice fishing & Sámi culture with zero walking loops"
    d10["trails"] = []
    d10["hourlySchedule"] = [
        {"time": "09:30 - 13:30", "activity": "Guided Lake Inari Snowmobile-Sleigh Ice Fishing + open-fire lunch on the ice (no walking).", "gmaps": gmaps("Visit Inari")},
        {"time": "14:00 - 16:30", "activity": "Siida Sámi Museum & Sajos cultural center indoors in Inari village.", "gmaps": gmaps("Siida Sami Museum Inari")},
        {"time": "18:30 - 20:30", "activity": "Arctic fine dining at Restaurant Aanaar (Tradition Hotel Kultahovi).", "gmaps": gmaps("Restaurant Aanaar Inari")},
        {"time": "21:00 - 01:00", "activity": "Lake Inari Aurora Night 2 (Ukonselkä / Myössäjärvi dark sky spots) before heading back to Kuusisaari.", "gmaps": gmaps("Lake Inari Shoreline", 68.9080, 27.0500)}
    ]
    d10["drivingLegs"] = [
        {"from": "Gold Digger's Timber (Kuusisaari)", "to": "Inari Village / Lake Inari", "dist": "~38 km", "time": "35 mins", "route": "Highway E75 North", "gmaps": gmaps("Ivalo to Inari Finland")}
    ]
    d10["ticketCosts"] = [
        {"item": "Lake Inari Snowmobile-Sleigh Ice Fishing Tour", "cost": "~€140–€180/pax", "url": "https://visitinari.fi/", "booked": False},
        {"item": "Siida Sámi Museum Admission", "cost": "~€15/pax", "url": "https://siida.fi/en/", "booked": False}
    ]
    d10["auroraSpots"] = [
        {"name": "Lake Inari North Horizon / Juutua Shore", "desc": "Zero city glare across frozen Lake Inari.", "coords": [68.9080, 27.0500], "gmaps": gmaps("Lake Inari Shoreline", 68.9080, 27.0500)}
    ]
    d10["supermarket"] = {"name": "K-Market Inari", "address": "Inarintie 40, 99870 Inari", "hours": "Mon Dec 21: 08:00 – 21:00", "gmaps": gmaps("K-Market Inari")}
    d10["tags"] = ["Plan C", "Confirmed Hotel", "⚠️ Tour Not Booked", "Ice Fishing", "Lake Inari"]

    # Day 11 (Dec 22 - Ivalo/Inari -> Amethyst Mine -> Posio - CHANGE REQUEST SENT!)
    d11 = by_day[11]
    d11["title"] = "Inari/Ivalo → Lampivaara Amethyst Mine (14:30) → Posio"
    d11["location"] = "Posio, Finland (via Luosto)"
    d11["coords"] = [66.1089, 28.1633]
    d11["gmaps"] = gmaps("Rantapolku 1 Posio", 66.1089, 28.1633)
    d11["distance"] = "~335 km (4h 45m – 5h 15m via Luosto)"
    d11["hotel"] = "Idyllic Sauna Cottage by the Lake (Rantapolku 1, Posio) — Change Sent for Dec 22–23"
    d11["hotelStatus"] = "modify"
    d11["bookingRef"] = "✏️ CHANGE REQUEST SENT (Conf: HMYPAMHXW9, Dec 22–23, S$ 211.91 SGD) — Awaiting Host Approval"
    d11["customBookingCard"] = {
        "name": "Idyllic Sauna Cottage by the Lake (Posio)",
        "status": "modify",
        "badge": "✏️ CHANGE REQUEST SENT",
        "agency": "Airbnb • Conf: HMYPAMHXW9 (New price: S$ 211.91 SGD, -S$ 167.76 diff)",
        "dates": "Requested: Tue, Dec 22 – Wed, Dec 23 (1 Night; free cancel until Dec 17, 3:00 PM)",
        "address": "Rantapolku 1, Posio, Lappi 97900, Finland",
        "action": "Change request sent to host (awaiting acceptance). Lampivaara Amethyst Mine is confirmed & paid (Ref: 10042357976, €156.00)."
    }
    d11["activities"] = "Check out Gold Digger's Timber by 11:00 → Ukko-Luosto parking lot (~190 km, ~2h 15m–2h 30m); 14:30 CONFIRMED Amethyst Pendolino snowcat tour (~2h, zero hiking); drive ~145 km (2h 25m) to Posio cottage; lakeside wood sauna & dock aurora."
    d11["scheduleNotes"] = "Plan C: Shorter 2h 15m drive from Ivalo/Kuusisaari makes 14:30 Amethyst Mine very relaxed"
    d11["trails"] = []
    d11["hourlySchedule"] = [
        {"time": "11:00 - 13:30", "activity": "Check out Gold Digger's Timber (by 11:00) → Drive E75 south to Ukko-Luosto parking lot (~190 km, ~2h 15m–2h 30m).", "gmaps": gmaps("Ukko-Luosto Parking Lot", 67.1450, 26.8850)},
        {"time": "14:30 - 16:30", "activity": "CONFIRMED: 14:30 Amethyst Pendolino heated snowcat up Lampivaara Fell (~2h tour & gem digging, no hiking).", "gmaps": gmaps("Lampivaara Amethyst Mine Luosto")},
        {"time": "16:30 - 19:00", "activity": "Drive Ukko-Luosto → Posio cottage at Rantapolku 1 (~145 km, ~2h 25m–2h 45m).", "gmaps": gmaps("Rantapolku 1 Posio")},
        {"time": "19:30 - 22:00", "activity": "Lakeside wood sauna & quiet aurora watch from Rantapolku dock on Lake Kitkajärvi.", "gmaps": gmaps("Rantapolku Posio", 66.1089, 28.1633)}
    ]
    d11["drivingLegs"] = [
        {"from": "Gold Digger's Timber (Inari/Ivalo)", "to": "Ukko-Luosto Parking Lot", "dist": "~190 km", "time": "2h 15m – 2h 30m", "route": "E75 / Road 962", "gmaps": gmaps("Ivalo to Luosto Finland")},
        {"from": "Ukko-Luosto", "to": "Posio (Rantapolku 1)", "dist": "~145 km", "time": "2h 25m – 2h 45m", "route": "E75 / Road 81 / Posio", "gmaps": gmaps("Luosto to Posio Finland")}
    ]
    d11["ticketCosts"] = [
        {"item": "Lampivaara Amethyst Mine Pendolino (Ref: 10042357976, Ukko-Luosto)", "cost": "€156.00 (PAID)", "url": "https://www.amethystmine.fi/visits/winter/", "booked": True}
    ]
    d11["supermarket"] = {"name": "S-Market Posio", "address": "Posiontie 44 (1.2 km from Rantapolku 1)", "hours": "Tue Dec 22: 07:00 – 21:00", "gmaps": gmaps("S-Market Posio")}
    d11["tags"] = ["Plan C", "✏️ Change Request Sent", "✅ Mine Paid", "Amethyst Pendolino", "Lakeside Sauna"]

    # Day 12 (Dec 23 - Riisitunturi Short Frozen Trees Walk -> Iso-Syöte)
    d12 = by_day[12]
    d12["title"] = "Riisitunturi Frozen Trees (Short Walk) → Iso-Syöte"
    d12["distance"] = "~120 km (~1h 40m total)"
    d12["activities"] = "10:00–12:00 peak twilight visit to Riisitunturi (GPS: Patoniementie 180, Posio) for a short 15–30 min out-and-back walk among tykky snow-monster trees (skip 4.3 km loop); drive ~1h 10m to Iso-Syöte Hakamajat Cottages; spa & dinner."
    d12["trails"] = [
        {
            "name": "Riisitunturi Entrance Tykky Trees (Short Out-and-Back, No Full Loop)",
            "distance": "0.5–1.5 km out-and-back (15–30 mins)",
            "duration": "15–30 mins",
            "elevation": "Gentle slope from car park",
            "terrain": "Heavy frost-encrusted tykky spruce trees start right at the parking entrance. Set GPS to Patoniementie 180, Posio (avoid summer-road misroutes) and turn back whenever ready. Pack microspikes.",
            "parkName": "Metsähallitus Riisitunturi National Park",
            "parkUrl": "https://www.nationalparks.fi/riisitunturinp",
            "trailheadGmaps": gmaps("Patoniementie 180 Posio")
        }
    ]
    d12["hourlySchedule"] = [
        {"time": "09:30 - 10:00", "activity": "Drive Posio cottage → Riisitunturi parking (Set GPS: Patoniementie 180, Posio, ~30 km, 25–30 mins).", "gmaps": gmaps("Patoniementie 180 Posio")},
        {"time": "10:00 - 12:00", "activity": "Peak twilight (10:45–13:25): Easy 15–30 min out-and-back walk from entrance among frozen tykky trees (skip full loop).", "gmaps": gmaps("Patoniementie 180 Posio")},
        {"time": "12:15 - 13:30", "activity": "Drive Riisitunturi → Iso-Syöte fell (~85–95 km, ~1h 10m).", "gmaps": gmaps("Posio to Iso-Syote")},
        {"time": "16:00 - 18:30", "activity": "Check into Hakamajat Cottages (16:00–22:00) & relax at fell-top spa.", "gmaps": gmaps("Hakamajat Cottages Syote")},
        {"time": "19:30 - 21:30", "activity": "Dinner at Restaurant Hilltop Iso-Syöte.", "gmaps": gmaps("Restaurant Hilltop Iso-Syote")}
    ]
    d12["drivingLegs"] = [
        {"from": "Posio (Rantapolku 1)", "to": "Riisitunturi Parking (Patoniementie 180)", "dist": "~30 km", "time": "25–30 mins", "route": "Road 3470", "gmaps": gmaps("Patoniementie 180 Posio")},
        {"from": "Riisitunturi", "to": "Iso-Syöte", "dist": "~90 km", "time": "~1h 10m", "route": "Road 863", "gmaps": gmaps("Posio to Iso-Syote")}
    ]
    d12["tags"] = ["Plan C", "Tykky Frozen Trees", "No Full Loop", "Confirmed Hotel"]

    # Day 13 (Dec 24 - Iso-Syöte Glass Igloo): Drop Pyhitys 3.0 km hike
    d13 = by_day[13]
    d13["title"] = "Iso-Syöte Glass Igloo & Christmas Eve Feast (No Hikes)"
    d13["activities"] = "Relaxed Christmas Eve on Iso-Syöte fell summit (drop Pyhitys 3.0 km hike); check into Syöte Igloos; private sauna, Christmas Eve gala feast, watch aurora from glass dome."
    d13["trails"] = []
    d13["hourlySchedule"] = [
        {"time": "10:00 - 12:00", "activity": "Relaxed morning at Hakamajat / fell-top snowy trees right outside cabin (stock groceries at K-Market before 14:00!).", "gmaps": gmaps("K-Market Iso-Syote")},
        {"time": "15:00 - 17:30", "activity": "Check into confirmed Syöte Igloos & private sauna session.", "gmaps": gmaps("Syote Igloos")},
        {"time": "18:00 - 21:00", "activity": "Christmas Eve Gala Dinner at Hotel Iso-Syöte.", "gmaps": gmaps("Hotel Iso-Syote Restaurant")}
    ]
    d13["tags"] = ["Plan C", "Christmas Eve", "Glass Igloo", "Confirmed Hotel"]

    # Day 14 (Dec 25 - Rovaniemi & VR Train): Drop Vikaköngäs 2.8 km loop
    d14 = by_day[14]
    d14["title"] = "Santa Claus Village & VR Sleeper Train (Zero Hikes)"
    d14["activities"] = "Drive Iso-Syöte to Rovaniemi (~160 km, 2h–2h 15m); flat stroll at Santa Claus Village (drop Vikaköngäs 2.8 km loop); return Enterprise car at RVN @ 20:30; board 21:00 VR Sleeper Train."
    d14["trails"] = []
    d14["hourlySchedule"] = [
        {"time": "10:00 - 12:15", "activity": "Drive Iso-Syöte → Rovaniemi (~160 km, 2h–2h 15m).", "gmaps": gmaps("Iso-Syote to Rovaniemi")},
        {"time": "12:15 - 18:30", "activity": "Explore Santa Claus Village & Arctic Circle Post Office (flat & festive).", "gmaps": gmaps("Santa Claus Village Rovaniemi")},
        {"time": "19:30 - 20:30", "activity": "Refuel & return Enterprise rental car at Rovaniemi Airport (RVN) by 20:30.", "gmaps": gmaps("Rovaniemi Airport")},
        {"time": "21:00", "activity": "Board VR Santa Claus Express Sleeper Train 274 to Helsinki.", "gmaps": gmaps("Rovaniemi Railway Station")}
    ]
    d14["tags"] = ["Plan C", "Confirmed Train", "Christmas Day"]

    # Day 20 (Dec 31 - Copenhagen): Mark existing SJ Train ticket as confirmed & paid
    d20 = by_day[20]
    for t in d20.get("ticketCosts", []):
        if "SJ Train" in t.get("item", ""):
            t["booked"] = True

    return days_c


days_route_c = build_route_c(days_route_b)

# Construct full payload
payload = {
    "routes": {
        "routeC": {"name": "Plan C: Max Abisko & Inari + Zero Heavy Loops (22 Days)", "days": days_route_c},
        "routeB": {"name": "Route B: High-Action Nature & Foodie Explorer (22 Days)", "days": days_route_b},
        "routeA": {"name": "Route A: Baseline Itinerary (Classic 22 Days)", "days": days_route_a}
    },
    "emergencyGuide": {
        "contacts": [
            {"country": "Unified Europe", "number": "112", "desc": "Emergency services (Police, Ambulance, Fire) - Works without SIM", "gmaps": gmaps("Nearest Police Station")},
            {"country": "Finland", "number": "+358 200 8080", "desc": "Autoliitto (Automobile and Touring Club of Finland Road Service)", "gmaps": gmaps("Autoliitto Helsinki")},
            {"country": "Sweden", "number": "+46 20 912 912", "desc": "Assistanskåren (Swedish Road & Towing Assistance)", "gmaps": gmaps("Assistanskaren Sweden")}
        ],
        "dosAndDonts": [
            "DO keep headlight lenses clean of slush and ice at every fuel stop.",
            "DO maintain 4-to-6 second follow distance behind snowplows & lorries to avoid gravel windshield chips.",
            "DO keep fuel tank above 50% capacity at all times in case of blizzard delays.",
            "DON'T slam on brakes or jerk steering wheel on black ice; pump brakes smoothly or let ABS work.",
            "DON'T leave wet gloves, boots, or water bottles in the car overnight (they will freeze solid)."
        ],
        "unstuckSteps": [
            "1. DIG OUT: Clear snow away from around all 4 tires and underneath the chassis frame with emergency shovel.",
            "2. ALIGN: Straighten steering wheel to minimize rolling resistance.",
            "3. DISABLE TCS: Temporarily turn off Traction Control (TCS / ESP button) so AWD can spin slightly and bite into grip.",
            "4. TRACTION MATS: Place car floor mats or tree branches directly under the drive wheels.",
            "5. ROCK VEHICLE: Shift smoothly between Drive (D) and Reverse (R), tapping gas gently to build momentum.",
            "6. TOW EYE: If pulled by another car, screw in the emergency tow eye from the trunk spare kit into front/rear bumper."
        ]
    },
    "packingChecklist": [
        {"cat": "Layering System", "items": ["2-3x Merino Wool Thermal Tops & Bottoms (200-260g)", "Fleece Jacket / Wool Sweater", "Packable Down Insulator Jacket", "Windproof & Waterproof Heavy Arctic Parka (-20°C)", "Insulated Snow Pants"]},
        {"cat": "Footwear & Accessories", "items": ["3-4x Thick Merino Wool Ski Socks", "Waterproof Arctic Winter Boots (Sorel/Baffin -30°C)", "Fleece-lined Windproof Beanie", "Balaclava & Wool Neck Gaiter", "Thermal Glove Liners + Waterproof Down Mittens"]},
        {"cat": "Car & Winter Safety", "items": ["Emergency Snow Shovel & Ice Scraper", "12V Car USB Charger & Heating Vent Phone Mount", "Thermal Water Flask & High-Calorie Trail Snacks", "10+ Pairs Hand & Toe Chemical Warmers"]},
        {"cat": "Photography & Aurora", "items": ["Camera with Manual Exposure + Wide Lens (f/1.4 - f/2.8)", "Sturdy Aluminum/Carbon Fiber Tripod", "Extra Camera Batteries (Keep in inner pocket!)", "Headlamp with RED Light Mode"]}
    ]
}

full_json = json.dumps(payload)

proc = subprocess.Popen(['openssl', 'enc', '-aes-256-cbc', '-md', 'md5', '-pass', 'pass:8520', '-base64', '-A'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
out, err = proc.communicate(input=full_json.encode('utf-8'))
enc_b64 = out.decode('utf-8').strip()

with open('data.js', 'w', encoding='utf-8') as f:
    f.write(f'const encryptedItineraryData = "{enc_b64}";\n')

print(f"✅ SUCCESSFULLY BUILT & ENCRYPTED ALL 22 DAYS FOR PLAN C, ROUTE B & ROUTE A!")
print(f"Plan C Days: {len(days_route_c)} | Route B Days: {len(days_route_b)} | Route A Days: {len(days_route_a)}")
print(f"Ciphertext length: {len(enc_b64)} bytes")
