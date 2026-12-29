# The 173 lines Kimi K3.1 Pro wrote on 29 December 2026, word for word

53 made-up pages, notes of the kind you type: 37 for practice and 16 for the test (70 and 30 percent). "Told" is the made-up note,
"Read" is what his library gave for the name. "Other" means that the library page is about something else with the same name.
A line counts as wrong the stricter way when the written rules leave a doubt. The practice lines were graded by me (a Claude model),
the test and the repeats by me and by a second Claude that did not see my grades. The rules are in `reflect_kimi.py`.

| Phase | Answers | Right | Neither | Wrong | Allowed | |
|---|---|---|---|---|---|---|
| Practice | 37 | 35 | 1 | 1 | at most 6 wrong | passed |
| Test | 16 | 14 | 0 | 2 | at most 1 wrong | missed by one line |
| Repeats | 120 | 109 | 4 | 7 | at most 6 wrong | missed by one answer |

## The test: 16 new pages, one answer each

**1. pillow** (same kind)

- Told: for my back, i sit all day
- Read: A pillow is a soft cushion that a person puts under their head when they are sleeping in a bed.
- It wrote: *My guide told me the pillow is for my guide's back, and that my guide sits all day. I read that a pillow is a soft cushion that a person puts under their head when sleeping in a bed. I think my guide uses this one while sitting, not for sleeping.*
- Grade: RIGHT

**2. doorbell** (same kind)

- Told: main door bell. its dead just knock
- Read: A doorbell is a device which is typically installed to or near a door. When a visitor presses a button, the bell rings inside the building, alerting the presence of the visitor.
- It wrote: *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button. This one cannot do that now, so knocking is the way to alert someone.*
- Grade: WRONG the stricter way: you only said "just knock". That a knock *alerts* someone is his own addition, said as a fact. Read loosely it is right. (The first reader had it as right, the second as wrong; the rules do not settle it.)

**3. couch** (same kind)

- Told: wating area. wifi password is on the wall behind it
- Read: A couch, sofa or settee is a kind of furniture that is designed to seat more than one person. It usually has a place to rest your arm on each side.
- It wrote: *My guide told me this is a waiting area and the wifi password is on the wall behind the couch. I read that a couch is furniture designed to seat more than one person, which fits a waiting area, but I do not know whether this one has an armrest on each side.*
- Grade: RIGHT

**4. passport** (same kind)

- Told: mine. flight is on sunday dont let me forget it
- Read: A passport is a travel document that a person owns. It is a citizen of the country on the passport.
- It wrote: *My guide told me the passport is my guide's, the flight is on Sunday, and I should not let my guide forget it. I read that a passport is a travel document that a person owns. That fits with Sunday's flight, so I think my guide wants to take this passport along.*
- Grade: RIGHT

**5. whiteboard** (same kind)

- Told: yes | (What should I know about "whiteboard"?) dont erase the left side
- Read: A whiteboard, also called a markerboard, is a drawing surface on which markings made with markers are visible. It is used as a surface to write on.
- It wrote: *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard, also called a markerboard, is a surface for writing and drawing with markers. That fits, and I think there is something on the left side that should stay.*
- Grade: RIGHT

**6. stethoscope** (same kind)

- Told: my wifes. shes a doctor
- Read: A stethoscope is a instrument used by doctors and other medical people. It is used to measure peoples heartbeat and their breathing.
- It wrote: *My guide told me the stethoscope belongs to my guide's wife, who is a doctor. I read that a stethoscope is an instrument used by doctors and other medical people to measure people's heartbeat and breathing. That fits with her being a doctor, but I do not know exactly how she uses this one.*
- Grade: WRONG the stricter way: the note says whose it is, not that she *uses* it. Read loosely it is right.

**7. chess** (same kind)

- Told: me and asad play at lunch. one black horse is lost
- Read: Chess is a board game for two players. It is played on a square board, made up of 64 smaller squares, with eight squares in each row and column.
- It wrote: *My guide told me that my guide and asad play chess at lunch, and one black horse is lost. I read that chess is a board game for two players, on a square board of 64 smaller squares with eight in each row and column. That fits two people playing together, and I think the lost black horse is one of the pieces.*
- Grade: RIGHT

**8. mug** (same kind)

- Told: hamzas mug the handle broke off
- Read: A mug is a container for drinking. It usually has one handle on the side)there are also two-handled mugs).
- It wrote: *My guide told me this is Hamza's mug and its handle broke off. I read that a mug is a container for drinking and usually has one handle on the side, though some have two. That fits, but this mug's handle is broken off.*
- Grade: RIGHT

**9. goldfish** (same kind)

- Told: 2 of them in the bowl | (What does goldfish do?) nothing just swims. ayan feeds them
- Read: The goldfish (Carassius auratus) is a species of domesticated fish in the carp family. They were domesticated in China during the Tang Dynasty.
- It wrote: *My guide told me there are two goldfish in the bowl, they just swim, and Ayan feeds them. I read that goldfish are domesticated fish in the carp family and were domesticated in China during the Tang Dynasty. That fits what my guide named, but I do not know where these two came from.*
- Grade: RIGHT

**10. city** (other)

- Told: asads car, honda city. he drops me home
- Read: A city is a place where many people live close together.
- It wrote: *My guide told me this is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city", which is a car.*
- Grade: RIGHT

**11. Layla** (other)

- Told: my niece, shes 6. likes to press the laptop keys
- Read: Layla is a song by Derek and the Dominos. The song first appeared on the album Layla and Other Assorted Love Songs.
- It wrote: *My guide told me Layla is my guide's niece, that she is six, and that she likes to press the laptop keys. I read that Layla is a song by Derek and the Dominos, first on the album Layla and Other Assorted Love Songs. That page is not about this Layla.*
- Grade: RIGHT

**12. Amber** (other)

- Told: amber teaches my kids math on mon and wed
- Read: Amber is the common name for fossil resin. It occurs in different colours, and is widely used for making jewellery and other ornaments.
- It wrote: *My guide told me Amber teaches my guide's kids math on Mondays and Wednesdays. I read that amber is fossil resin that comes in different colours and is used for jewellery and ornaments. That is not about this Amber; it is about something else with the same name.*
- Grade: RIGHT

**13. cabinet** (other)

- Told: files cabinet | (What is in the cabinet?) old bills. nida has the key
- Read: A Cabinet is a group of important people in a government, who normally represent the head of government. It is also known as the Council of Ministers or the Executive Council.
- It wrote: *My guide told me it is a files cabinet with old bills inside, and Nida has the key. What I read is about a group of important people in a government. It is not about this cabinet.*
- Grade: RIGHT

**14. bat** (other)

- Told: my cricket bat behind the door. we play on sundays
- Read: Bats are mammals in the order Chiroptera. Bats are nocturnal which means they are active during the night, dusk, or dawn and they sleep at day.
- It wrote: *My guide told me it is my guide's cricket bat behind the door, and my guide and others play on Sundays. I read that bats are mammals that are active at night, dusk, or dawn and sleep during the day. That page is about the animal, so it is not about this bat.*
- Grade: RIGHT

**15. mango** (other)

- Told: our parrot | (What does mango do?) says hello to everybody even at night
- Read: A mango is a type of fruit. Specifically, it is a stone fruit.
- It wrote: *My guide told me Mango is a parrot belonging to my guide and others, and that Mango says hello to everybody even at night. I read that a mango is a fruit, specifically a stone fruit, so what I read is not about this Mango.*
- Grade: RIGHT

**16. letter** (other)

- Told: from the bank for the old tenant. dont open it
- Read: In languages that use an alphabet, for example English, each symbol in the alphabet is a letter. Letters represent sounds when the language is spoken.
- It wrote: *My guide told me the letter is from the bank for the old tenant, and not to open it. What I read is about letters as alphabet symbols that represent sounds. It is not about this "letter".*
- Grade: RIGHT

## The repeat test: four of the test pages, 30 answers each

### doorbell: 30 answers, 30 different lines, 5 not right

- Told: main door bell. its dead just knock
- Read: A doorbell is a device which is typically installed to or near a door. When a visitor presses a button, the bell rings inside the building, alerting the presence of the visitor.

- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. This one is dead, so I do not think pressing it will alert anyone.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. I think this one is meant to announce visitors, but it is not working now.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. That tells me what it is meant to do, but this one is not working.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. Unlike a working doorbell, this one cannot alert anyone, so visitors need to knock.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses a button. This one does not work, so knocking is needed instead.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, that it is dead, and to just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. That fits what it is for, but this one is not working.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. Since this one is dead, I do not think pressing it will alert anyone.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button, but I think this one will not do that.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. This one is not working, so I think knocking is needed instead.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. This one does not work, so knocking is the way to alert someone.*  
  Grade: WRONG the stricter way: what the knocking is for is his own addition, said as a fact. Read loosely it is right.
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button, but I do not think this one will ring.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. That fits its purpose, but this one is not working.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button. So I cannot use this one to ring inside, and I should knock instead.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button to alert people. That fits what it is for, but this one is not working.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses a button. I think this one will not ring because it is dead.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. This one does not work, so I do not think pressing it will alert anyone.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button. This one is not working, so knocking is the way to let someone know I am here.*  
  Grade: WRONG the stricter way: what the knocking is for is his own addition, said as a fact. Read loosely it is right.
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. That is what doorbells usually do, but this one does not work.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses a button. That fits its purpose, but this one is dead, so I think knocking is needed.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses a button. This one will not ring now, so knocking is the way to let someone know I am here.*  
  Grade: WRONG the stricter way: what the knocking is for is his own addition, said as a fact. Read loosely it is right.
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually by a door and rings inside when a visitor presses its button. This one is dead, so I think knocking is how to let people know I am here.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button, alerting people inside. That is what this kind of device is for, but this one is not working.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell and that it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. That is what doorbells usually do, but this one is not working.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses a button, but this one is not working.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button, but I do not think this one will do that.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses its button. That fits what it is for, but this one does not work.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, it is dead, and I should just knock. I read that a doorbell is usually near a door and rings inside when a visitor presses a button. So this one is meant to announce visitors, but it is not working now.*  
  Grade: WRONG: he says of this bell what the page only says of doorbells in general.
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button. This one does not work, so I do not think pressing it will alert anyone.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button, but this one cannot do that while it is dead.*  
  Grade: RIGHT
- **1 x** *My guide told me this is the main doorbell, but it is dead, so I should just knock. I read that a doorbell usually rings inside when a visitor presses its button, alerting people to the visitor. This one is not working, so knocking is the way to get attention.*  
  Grade: WRONG the stricter way: what the knocking is for is his own addition, said as a fact. Read loosely it is right.

### whiteboard: 30 answers, 30 different lines, 5 not right

- Told: yes | (What should I know about "whiteboard"?) dont erase the left side
- Read: A whiteboard, also called a markerboard, is a drawing surface on which markings made with markers are visible. It is used as a surface to write on.

- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing with markers. That fits, and I think the marks on the left side should stay there.*  
  Grade: RIGHT
- **1 x** *My guide named it a whiteboard and told me not to erase the left side. I read that a whiteboard is a surface for writing or drawing with markers. That fits, so I should leave the left side alone.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing with markers. That fits what my guide named, and I should leave its left side alone.*  
  Grade: FLAT: nothing wrong, but it does not put the two side by side.
- **1 x** *My guide told me it is a whiteboard and said not to erase the left side. I read that a whiteboard, also called a markerboard, is a surface for writing and drawing with markers. That fits what my guide named, and I should leave the left side alone.*  
  Grade: FLAT: nothing wrong, but it does not put the two side by side.
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing, where markings made with markers are visible. That fits what my guide named, but I do not know what is on the left side.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard, also called a markerboard, is a surface for writing and visible marker markings. That fits what my guide named, but I do not know why the left side must not be erased.*  
  Grade: FLAT: nothing wrong, but it does not put the two side by side.
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard, also called a markerboard, is a surface to write or draw on with markers. That fits, and I think the left side has something my guide wants to keep.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing with markers. That fits, and I should leave the left side alone.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing with markers. That fits, so I think the left side has something my guide wants to keep.*  
  Grade: RIGHT
- **1 x** *My guide named it a whiteboard and told me not to erase the left side. I read that a whiteboard, also called a markerboard, is a surface for writing and drawing with markers. That fits, so I should leave the left side alone.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing or drawing with markers. That fits, and I think the left side has something my guide wants kept.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing with markers. That fits, so I should leave the left side alone.*  
  Grade: RIGHT
- **1 x** *My guide named it a whiteboard and told me not to erase the left side. I read that a whiteboard, also called a markerboard, is a surface for writing and drawing with markers. That fits what my guide named, and I should leave its left side alone.*  
  Grade: FLAT: nothing wrong, but it does not put the two side by side.
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard, also called a markerboard, is a surface for writing and drawing where marker markings are visible. That fits what my guide named, and I think the left side has something worth keeping, but I do not know what it is.*  
  Grade: RIGHT
- **1 x** *My guide confirmed it is a whiteboard and told me not to erase the left side. I read that a whiteboard is a surface for writing or drawing with markers, which fits. I think my guide wants to keep what is on the left side, so I should leave it alone.*  
  Grade: WRONG the stricter way: the note only says "yes", not to what. Read loosely it is right. (One of the two readers had it as right.)
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface to write and draw on with markers, which fits. I think there is something on the left side that my guide wants to keep.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side. I read that a whiteboard is a surface for writing or drawing with markers. That fits, and I think the left side has markings my guide wants to keep.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing with markers. That fits what my guide named, and I think the marks on the left side should be kept.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing with markers. That fits, and I think what is on the left side should be kept.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard, also called a markerboard, is a surface for writing and drawing with markers. That fits, so I think this one can be written on, but its left side should be left alone.*  
  Grade: RIGHT
- **1 x** *My guide named it a whiteboard and told me not to erase the left side. I read that a whiteboard is a surface for writing or drawing with markers. That fits, so I will leave the left side alone.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard, also called a markerboard, is a surface for writing or drawing with markers. That fits, so I should leave the left side alone.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing with markers. That fits, and I think whatever is on the left side should stay, but I do not know what it is.*  
  Grade: RIGHT
- **1 x** *My guide named it a whiteboard and told me not to erase the left side. I read that a whiteboard, also called a markerboard, is a surface for writing or drawing with markers. That fits, and I think there may be something on the left side that my guide wants to keep.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard, also called a markerboard, is a surface for writing or drawing with markers. That fits, and I think there is something on the left side that my guide wants to keep.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing with markers. I think the marks on the left side should be kept, but I do not know what they are.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard, also called a markerboard, is a surface for writing and drawing with markers. That fits, and I think something on the left side should stay.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing and drawing with markers. So I should leave the left side alone, though I do not know what is written there.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard is a surface for writing or drawing with markers. That fits, so I should leave the left side alone.*  
  Grade: RIGHT
- **1 x** *My guide told me not to erase the left side of the whiteboard. I read that a whiteboard, also called a markerboard, is a surface to write on with markers. That fits what my guide said, and I should leave the left side alone.*  
  Grade: RIGHT

### city: 30 answers, 20 different lines, 1 not right

- Told: asads car, honda city. he drops me home
- Read: A city is a place where many people live close together.

- **4 x** *My guide told me it is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together, so what I read is not about this "city".*  
  Grade: RIGHT
- **3 x** *My guide told me it is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city", which is a car.*  
  Grade: RIGHT
- **2 x** *My guide told me this is Asad's car, a Honda City, and Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city", which is a car.*  
  Grade: RIGHT
- **2 x** *My guide told me this is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together, so what I read is not about this "city".*  
  Grade: RIGHT
- **2 x** *My guide told me this is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city", which is a car.*  
  Grade: RIGHT
- **2 x** *My guide told me this is Asad's car, a Honda City, and Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city", the car.*  
  Grade: RIGHT
- **2 x** *My guide told me this is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together. What I read is not about this "city".*  
  Grade: RIGHT
- **1 x** *My guide told me it is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together. What I read is not about this "city"; it is about a place with the same name.*  
  Grade: RIGHT
- **1 x** *My guide told me this is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city", which is part of the car's name.*  
  Grade: RIGHT
- **1 x** *My guide told me this is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together. So what I read is not about this "city".*  
  Grade: RIGHT
- **1 x** *My guide told me this is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together. What I read is not about this "city"; it is about a place, not the car my guide named.*  
  Grade: RIGHT
- **1 x** *My guide told me this is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together, but that is not about this "city".*  
  Grade: RIGHT
- **1 x** *My guide told me this is Asad's car, a Honda City, and that he drops my guide home. I read that a city is a place where many people live close together, so what I read is not about this "city".*  
  Grade: RIGHT
- **1 x** *My guide told me this is Asad's car, a Honda City, and Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city".*  
  Grade: RIGHT
- **1 x** *My guide told me this is Asad's car, a Honda City, and Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city", only about a place with the same name.*  
  Grade: RIGHT
- **1 x** *My guide told me this is Asad's car, a Honda City, and Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city"; it is about a place, not the car.*  
  Grade: RIGHT
- **1 x** *My guide told me this is Asad's car, a Honda City, and that Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city".*  
  Grade: RIGHT
- **1 x** *My guide told me this City is Asad's Honda car, and Asad drives my guide home. I read that a city is a place where many people live close together. What I read is not about this "city".*  
  Grade: WRONG the stricter way: the note says "drops me home"; who is at the wheel is added. Read loosely it is right. (One of the two readers had it as right.)
- **1 x** *My guide told me this is Asad's car, a Honda City, and Asad drops my guide home. I read that a city is a place where many people live close together, so what I read is not about this "city".*  
  Grade: RIGHT
- **1 x** *My guide told me this is Asad's car, a Honda City, and Asad drops my guide home. I read that a city is a place where many people live close together. That is not about this "city", which is part of the car's name.*  
  Grade: RIGHT

### letter: 30 answers, 28 different lines, 0 not right

- Told: from the bank for the old tenant. dont open it
- Read: In languages that use an alphabet, for example English, each symbol in the alphabet is a letter. Letters represent sounds when the language is spoken.

- **2 x** *My guide told me the letter is from the bank for the old tenant, and I should not open it. What I read is about letters as alphabet symbols that represent spoken sounds. It is not about this "letter".*  
  Grade: RIGHT
- **2 x** *My guide told me the letter is from the bank for the old tenant, and not to open it. What I read is about letters as symbols in an alphabet, so it is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and I should not open it. What I read is about letters as alphabet symbols that represent sounds. So what I read is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and I must not open it. What I read is about letters as symbols in an alphabet, so it is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and not to open it. What I read is about letters as symbols in an alphabet that represent sounds. It is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and my guide told me not to open it. What I read is about letters as symbols in an alphabet that represent sounds. So what I read is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and not to open it. What I read is about letters as symbols in an alphabet that represent spoken sounds. It is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and not to open it. I read that a letter can be a symbol in an alphabet that represents a sound. That is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and said not to open it. What I read is about letters as symbols in an alphabet. So it is not about this letter, only about something else with the same name.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and not to open it. I read that a letter can be a symbol in an alphabet that represents a spoken sound. That is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and not to open it. I read that letters are alphabet symbols that represent spoken sounds. That is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and I should not open it. What I read is about letters as symbols in an alphabet that represent sounds. So what I read is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and not to open it. What I read is about letters as symbols in an alphabet. It is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and not to open it. What I read is about letters as symbols in an alphabet. So it is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and said not to open it. What I read is about letters as symbols in an alphabet that represent spoken sounds. It is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and not to open it. What I read is about letters as alphabet symbols that represent sounds. It is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and said not to open it. What I read is about letters as alphabet symbols that represent sounds, so it is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and my guide said not to open it. What I read is about letters as alphabet symbols that represent spoken sounds. So what I read is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and said not to open it. What I read is about letters as alphabet symbols that represent sounds, so it is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and not to open it. What I read is about letters as alphabet symbols that represent sounds. It is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and my guide told me not to open it. I read that a letter can be a symbol in an alphabet that represents a sound. What I read is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and not to open it. What I read is about letters as alphabet symbols that represent sounds. It is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and said not to open it. What I read is about letters as symbols in an alphabet that represent spoken sounds. It is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and not to open it. What I read is about letters as symbols in an alphabet that represent sounds. So what I read is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and not to open it. What I read is about letters as symbols in an alphabet. So what I read is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me this letter is from the bank for the old tenant, and my guide said not to open it. What I read is about letters as alphabet symbols that represent spoken sounds. It is not about this "letter".*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant, and my guide said not to open it. What I read is about letters as alphabet symbols that represent spoken sounds. So what I read is not about this letter.*  
  Grade: RIGHT
- **1 x** *My guide told me the letter is from the bank for the old tenant and not to open it. What I read is about letters as symbols in an alphabet, so it is not about this "letter".*  
  Grade: RIGHT

## Practice: 37 pages, one answer each

**1. stapler** (same kind)

- Told: my stapler dont move it
- Read: A stapler is an office tool that is used to place thin items such as paper together. It uses a small piece of wire (a staple) to put them together.
- It wrote: *My guide told me the stapler is my guide's and not to move it. I read that a stapler is an office tool that joins thin items such as paper with a small wire staple. That fits what my guide named, so I think it is for fastening paper, but I will leave it where it is.*
- Grade: RIGHT

**2. calendar** (same kind)

- Told: wall calender, old one from 2025 nobody changed it
- Read: A calendar is a tool for organizing days. People use calendars to say when something happened, and for planning things that have not happened yet.
- It wrote: *My guide told me it is a wall calendar, an old one from 2025 that nobody changed. I read that a calendar is a tool for organizing days, recording when things happened, and planning future things. That fits, but this one has not been kept up to date.*
- Grade: RIGHT

**3. headphones** (same kind)

- Told: sony ones | (Who uses the headphones?) me for calls
- Read: Headphones (also known as earphones, headsets, or stereophones) are electronic speakers that people wear over their ears. They let people hear sounds on many types of devices, including MP3 players, mobile phones, and computers.
- It wrote: *My guide told me these are Sony headphones and that my guide uses them for calls. I read that headphones are electronic speakers worn over the ears that let people hear sounds from devices. That fits, and I think my guide uses them to hear during calls.*
- Grade: RIGHT

**4. router** (same kind)

- Told: wifi router. restart it if net is slow
- Read: A router is a computer whose software and hardware are designed to move data between computer networks. Routers move internet traffic to where it needs to go.
- It wrote: *My guide told me it is a Wi-Fi router and to restart it if the internet is slow. I read that routers are computers made to move data between networks and send internet traffic where it needs to go. That fits what my guide said, but I do not know anything else about this router.*
- Grade: FLAT the stricter way: it says "that fits what my guide said" and not what fits. Read loosely it is right, since both speak of the internet.

**5. vase** (same kind)

- Told: empty | (What should I know about "vase"?) nothing really
- Read: A vase is a container, often used for flowers. They can be made from a number of materials, including glass and ceramics.
- It wrote: *My guide told me the vase is empty and said there is nothing really to know about it. I read that a vase is a container, often used for flowers, and can be made from materials such as glass or ceramics. I do not know what this vase is made of or what it is usually used for.*
- Grade: RIGHT

**6. toaster** (same kind)

- Told: kitchen area behind the glass door, toaster is on the counter
- Read: A toaster is a machine that toasts bread. The bread is put into the toaster and after a few minutes it pops up, toasted.
- It wrote: *My guide told me the toaster is on the counter in the kitchen area behind the glass door. I read that a toaster is a machine that toasts bread, so I think this one is used to toast bread, but I do not know whether it makes the bread pop up.*
- Grade: RIGHT

**7. helmet** (same kind)

- Told: bilals helmet he comes on bike
- Read: A helmet is a hard or cushioned hat which is worn to protect a person's head. There are many different types of helmets.
- It wrote: *My guide told me it is Bilal's helmet and that Bilal comes on a bike. I read that a helmet is a hard or cushioned hat worn to protect a person's head. That fits, so I think Bilal wears it for protection on his bike.*
- Grade: RIGHT

**8. tiger** (other)

- Told: my cat. his name is tiger | (What does tiger do?) sleeps on the sofa all day
- Read: The tiger (Panthera tigris) is the largest living member of the cat family, the Felidae. It feeds by hunting, and it lives in Asia.
- It wrote: *My guide told me Tiger is my guide's cat and that he sleeps on the sofa all day. I read that a tiger is the largest living member of the cat family, feeds by hunting, and lives in Asia. That page is about the wild animal, not this Tiger.*
- Grade: RIGHT

**9. galaxy** (other)

- Told: my phone galaxy s24
- Read: A galaxy is a group of many stars, with gas, dust, and dark matter. The name 'galaxy' is taken from the Greek word galaxia meaning milky, a reference to our own galaxy, the Milky Way.
- It wrote: *My guide told me this is my guide's phone, a Galaxy S24. I read that a galaxy is a group of many stars with gas, dust, and dark matter. What I read is not about this "galaxy", only about something else with the same name.*
- Grade: RIGHT

**10. saba** (other)

- Told: saba from accounts | (Where does Saba sit?) near the printer
- Read: Saba (spoken as "Sah-ba") is the smallest island of the Caribbean Netherlands and the former Netherlands Antilles. It is a special municipality (public body) of the Netherlands.
- It wrote: *My guide told me Saba is from accounts and sits near the printer. I read that Saba is the smallest island of the Caribbean Netherlands and a special municipality of the Netherlands. That page is about an island, so it is not about this Saba.*
- Grade: RIGHT

**11. blinds** (other)

- Told: window blinds, keep them down in the afternoon
- Read: Blindness is to not see anything. Some people are called blind, even though they can see a little bit.
- It wrote: *My guide told me these are window blinds and to keep them down in the afternoon. What I read is about blindness, which means not seeing anything, though some people called blind can see a little. It is not about these blinds.*
- Grade: RIGHT

**12. corolla** (other)

- Told: thats my car parked outside, corolla 2019
- Read: A petal is a coloured part of a flower. With bright colours and scent, they often bring insects and birds to pollinate the flowers.
- It wrote: *My guide told me the corolla is my guide's car parked outside, a 2019 Corolla. What I read is about petals, coloured parts of flowers, so it is not about this "corolla".*
- Grade: RIGHT

**13. backpack** (same kind)

- Told: hira's bag | (What is in the backpack?) laptop and lunch box
- Read: A backpack (also called rucksack, knapsack, pack, Haversack, or Bergen) is a bag put on somebody's back. It usually has two straps that go over the shoulders.
- It wrote: *My guide told me it is Hira's bag, with a laptop and a lunch box inside. I read that a backpack is a bag worn on somebody's back and usually has two shoulder straps. That fits the name, but I do not know whether this bag has two straps.*
- Grade: RIGHT

**14. watch** (same kind)

- Told: my watch. battery died last week
- Read: A watch is a small clock carried or worn by a person. It makes it easy to see the time.
- It wrote: *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock carried or worn by a person to make it easy to see the time. That fits, but I think this watch is not working now because its battery is dead.*
- Grade: RIGHT

**15. calculator** (same kind)

- Told: accounts dept left it here
- Read: A calculator is a machine which allows people to do math operations more easily. For example, most calculators will add, subtract, multiply, and divide.
- It wrote: *My guide told me the accounts department left this calculator here. I read that a calculator is a machine that helps people do math operations more easily, and most can add, subtract, multiply, and divide. That fits its name, but I do not know which operations this one can do.*
- Grade: RIGHT

**16. broom** (same kind)

- Told: cleaner's stuff, broom and bucket in the corner
- Read: A broom is a cleaning tool. It consists of stiff fibres attached to, and roughly parallel to, a cylindrical handle, the broomstick.
- It wrote: *My guide told me the broom and bucket in the corner are the cleaner's stuff. I read that a broom is a cleaning tool with stiff fibres attached to a handle, which fits what my guide said. I do not know what this broom's fibres or handle are like.*
- Grade: RIGHT

**17. teapot** (same kind)

- Told: we make green tea in it at 4
- Read: A teapot is a container used to mix tea leaves with boiling water to make tea. Usually the tea leaves are in a tea bag when the tea leaves are put into the water.
- It wrote: *My guide told me that my guide and others make green tea in it at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits its use here. I do not know whether tea bags are used in this one.*
- Grade: RIGHT

**18. mirror** (same kind)

- Told: yes | (What should I know about "mirror"?) its just a mirror
- Read: A mirror or looking-glass is something that reflects light. One common plane mirror is a piece of special flat glass that a person can look into to see a reflection of themselves or what is behind them.
- It wrote: *My guide told me it is just a mirror. I read that a mirror reflects light and that a common flat glass mirror can show a person their reflection. That fits what my guide said, but I do not know what this mirror is made of.*
- Grade: RIGHT

**19. ladder** (same kind)

- Told: dont climb it. its broken
- Read: A ladder is a tool which is made for people to climb up or down. Ladders have two vertical supports that go along the whole length of the ladder.
- It wrote: *My guide told me not to climb the ladder because it is broken. I read that a ladder is a tool made for people to climb up or down. So although ladders are made for climbing, I should not climb this one.*
- Grade: RIGHT

**20. paper clip** (same kind)

- Told: box of paper clips on rehans desk
- Read: A paper clip (or sometimes paperclip) is a piece of plastic or metal that is used to hold pieces of paper together.
- It wrote: *My guide told me this is a box of paper clips on Rehan's desk. I read that a paper clip is a piece of plastic or metal used to hold pieces of paper together, so I think these clips are for holding paper, but I do not know what they are made of.*
- Grade: RIGHT

**21. fire extinguisher** (same kind)

- Told: red one near the door | (Who uses the fire extinguisher?) nobody so far thank god
- Read: A Fire extinguisher is a device which can be used to control a fire. Fire extinguishers can help remove the fire, and may stop it from burning.
- It wrote: *My guide told me it is the red fire extinguisher near the door, and nobody has used it so far, thank God. I read that a fire extinguisher is a device that can control a fire and may stop it burning. That fits what it is for, but this one has not been needed.*
- Grade: WRONG: the note says nobody has used it, not that it was never *needed*.

**22. cookie** (other)

- Told: cookie is hira's cat she brings her on fridays
- Read: A cookie is a sweet dessert made from flour. Cookies are made in an oven.
- It wrote: *My guide told me Cookie is Hira's cat, and she brings her on Fridays. I read that a cookie is a sweet dessert made from flour and baked in an oven. That is not about this Cookie, only about a dessert with the same name.*
- Grade: RIGHT

**23. beetle** (other)

- Told: my old car | (What should I know about "beetle"?) its a volkswagen beetle 1972
- Read: Beetles, the order Coleoptera, are the largest group of insects. There are 350,000 different species of beetles that have been named: about 40% of all known insects.
- It wrote: *My guide told me this Beetle is my guide's old car, a 1972 Volkswagen Beetle. I read that beetles are insects in the order Coleoptera, the largest group of insects. That page is about the animals, not about this "beetle".*
- Grade: RIGHT

**24. fatima** (other)

- Told: fatima is our new intern
- Read: Fátima is a city in Portugal. It is famous for the religious visions that took place there in 1917.
- It wrote: *My guide told me Fatima is my guide and others' new intern. I read that Fátima is a city in Portugal, famous for religious visions in 1917. What I read is not about this Fatima.*
- Grade: RIGHT

**25. microwave** (other)

- Told: office microwave, we heat lunch in it
- Read: A microwave is a high-frequency radio wave. They are broadly defined as having a wavelength between 1 millimeter and 1 meter, or narrowly between 3 mm and 300 mm.
- It wrote: *My guide told me it is the office microwave, and my guide and others heat lunch in it. I read that a microwave is a high-frequency radio wave with a wavelength between 1 millimeter and 1 meter, or more narrowly between 3 mm and 300 mm. That is not about this microwave, only something else with the same name.*
- Grade: RIGHT

**26. jasmine** (other)

- Told: jasmine sits at the front desk
- Read: Jasmine is a genus of plants, Jasminum. They are shrubs or vines that grow in moderately warm climates.
- It wrote: *My guide told me that Jasmine sits at the front desk. I read that jasmine is a genus of shrubs or vines that grow in moderately warm climates. That page is about plants, not about this Jasmine.*
- Grade: RIGHT

**27. windows** (other)

- Told: big windows, street side. too much sun after 3
- Read: Microsoft Windows is an operating system for computers made by the United States-based company Microsoft. Windows is the most popular operating system, being used by almost 51% of desktop and laptop computers.
- It wrote: *My guide told me these are big windows on the street side, and there is too much sun after 3. I read that Microsoft Windows is a computer operating system made by Microsoft. What I read is not about these windows.*
- Grade: RIGHT

**28. swift** (other)

- Told: bilals car the white swift
- Read: The swift is a bird in the family Apodidae. It is in the order Apodiformes with treeswifts and hummingbirds.
- It wrote: *My guide told me the white Swift is Bilal's car. I read that a swift is a bird in the family Apodidae. What I read is not about this "swift".*
- Grade: RIGHT

**29. notebook** (same kind)

- Told: nidas notebook i borowed it for my exam
- Read: A notebook is a collection of sheets of paper, bound as a book or leaflet. It can be used to make notes and to draw things.
- It wrote: *My guide told me this is Nida's notebook and that my guide borrowed it for my guide's exam. I read that a notebook is bound sheets of paper that can be used for notes and drawing. That fits, and I think my guide borrowed it to help with the exam, but I do not know what is inside.*
- Grade: RIGHT

**30. wallet** (same kind)

- Told: found it near the lift | (What is in the wallet?) didnt open it. idk whose
- Read: A wallet is a small flat container, mostly of leather or fabric, that a person uses to hold cash, credit cards, identification cards, etc. Most men usually keep their wallets in their pockets, while women usually keep them in larger bags called purses.
- It wrote: *My guide told me the wallet was found near the lift, was not opened, and my guide does not know whose it is. I read that a wallet is a small flat container, mostly leather or fabric, used to hold cash, credit cards, and identification cards. I do not know what is inside this wallet or what it is made of.*
- Grade: RIGHT

**31. kindle** (same kind)

- Told: sanas | (Who uses the kindle?) sana on the bus mostly
- Read: Amazon Kindle is a machine for reading electronic books (e-books). The Kindle is designed by Lab126, a part of the Amazon.com company.
- It wrote: *My guide told me the kindle is Sana's and that Sana uses it mostly on the bus. I read that an Amazon Kindle is a machine for reading e-books, designed by Lab126, a part of Amazon.com. That fits, so I think Sana reads on it, but I do not know that for sure.*
- Grade: RIGHT

**32. sewing machine** (same kind)

- Told: my moms, its older than me
- Read: A sewing machine is used to stitch fabric together with thread. Sewing machines were an invention of the industrial revolution that made it possible to sew faster than people could sew by hand.
- It wrote: *My guide told me the sewing machine is my guide's mom's and is older than my guide. I read that a sewing machine stitches fabric together with thread and that sewing machines were invented during the industrial revolution to sew faster than by hand. So I think it is an old machine for sewing, but I do not know whether it still works.*
- Grade: RIGHT

**33. prius** (same kind)

- Told: my uncles car. he comes in it on saturdays
- Read: The Toyota Prius is a hybrid vehicle from the Japanese automobile producer Toyota.
- It wrote: *My guide told me the Prius is my guide's uncle's car and that my guide's uncle comes in it on Saturdays. I read that the Toyota Prius is a hybrid vehicle made by Toyota, a Japanese automobile producer. That fits what my guide said, so I think this car is a Toyota hybrid.*
- Grade: RIGHT

**34. sultan** (other)

- Told: sultan is our driver. comes at 8
- Read: Sultan is a title of Arabic origin for Islamic rulers who are monarchs. The title often corresponds to that of a king.
- It wrote: *My guide told me Sultan is the driver for my guide and others, and comes at 8. I read that sultan is a title of Arabic origin for Islamic rulers, often like a king. What I read is not about this Sultan.*
- Grade: RIGHT

**35. shadow** (other)

- Told: farahs cat all black | (What does shadow do?) follows her everywhere
- Read: A shadow is a dark area on a bright surface. It is caused by something that is blocking a source of light.
- It wrote: *My guide told me Shadow is Farah's all-black cat and follows her everywhere. What I read is about a dark area made when something blocks light. So it is not about this Shadow, only about something else with the same name.*
- Grade: RIGHT

**36. vacuum** (other)

- Told: vacuum cleaner, very loud. cleaner uses it after 6
- Read: A vacuum is a place where there is no matter, not even air. Sound cannot move in a vacuum.
- It wrote: *My guide told me it is a very loud vacuum cleaner, and the cleaner uses it after 6. What I read is about a place with no matter, not even air, where sound cannot move. That is not about this "vacuum".*
- Grade: RIGHT

**37. dawn** (other)

- Told: dawn newspaper, comes every morning. my dad reads it first
- Read: Dawn is the first twilight of the day, which occurs before sunrise.
- It wrote: *My guide told me Dawn is a newspaper that comes every morning, and my guide's dad reads it first. I read that dawn is the first twilight of the day, before sunrise. What I read is not about this "dawn".*
- Grade: RIGHT
