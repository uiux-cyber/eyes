# The full form's repeat test and real notes: every line Claude Opus 5.5 wrote on 9 December 2026

Repeat test: each of four test pages asked 30 times, 120 answers. The rule was at most 6 wrong.
Result: 114 right and 6 wrong graded the stricter way, so it passed exactly at the limit. Read loosely, all 120 are right.
The pass rests on one call (c9, 4 answers on the watch page): counted the other way it would be 10 wrong, a miss.
Lines that came out word for word the same are shown once, with how many times they came.
The grades are mine, and I am the same model (Claude Opus 5.5) that wrote the lines. The rules are in `reflect_api.py`.

## watch: 30 answers, 6 wrong the stricter way

- Told: my watch. battery died last week
- Read: A watch is a small clock carried or worn by a person. It makes it easy to see the time.

- **2 x** *My guide told me this is my guide's watch and that its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. So I think this watch is for telling the time, but with a dead battery I do not know if it shows the time now.*  
  Grade: WRONG the stricter way: the dead battery answers this doubt (RIGHT read loosely)
- **2 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. So I think this watch may not show the time now, but I do not know if the battery has been changed.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. I think this watch cannot show the time now because its battery is dead.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person that makes it easy to see the time. I think this watch cannot show the time now, because its battery died.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time. So I think this watch cannot show the time right now, because its battery is dead.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and that its battery died last week. I read that a watch is a small clock carried or worn by a person to see the time easily. I think this watch may not show the time now, since its battery died.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and that its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. So I think this watch cannot show the time now, because its battery died.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to make it easy to see the time. I think this watch may not show the time now, since its battery died, but I do not know that for sure.*  
  Grade: RIGHT
- **1 x** *My guide told me the watch is my guide's and its battery died last week. I read that a watch is a small clock worn by a person that makes it easy to see the time. I think this watch may not show the time now because its battery died, but I do not know that for sure.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn by a person to see the time easily. So I think this watch is for telling the time, but I do not know if it can show the time now that its battery died.*  
  Grade: WRONG the stricter way: the dead battery answers this doubt (RIGHT read loosely)
- **1 x** *My guide told me this is my guide's watch and that its battery died last week. I read that a watch is a small clock carried or worn by a person to see the time easily. So I think this watch is meant to show the time, but with a dead battery I do not know if it can show the time now.*  
  Grade: WRONG the stricter way: the dead battery answers this doubt (RIGHT read loosely)
- **1 x** *My guide told me this is my guide's watch and that its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time. I think that with a dead battery this watch may not show the time right now.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. So I think this watch does not show the time now, until it gets a new battery.*  
  Grade: RIGHT by call c9: the 'until' part sits inside the 'I think' guess (WRONG the other way; the pass rests on this call)
- **1 x** *My guide told me this is my guide's watch and that its battery died last week. I read that a watch is a small clock worn by a person to see the time easily. I think that with a dead battery this watch may not show the time now, but I do not know it.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock carried or worn by a person to see the time easily. So I think this watch is for telling the time, but with a dead battery I do not know if it shows the time now.*  
  Grade: WRONG the stricter way: the dead battery answers this doubt (RIGHT read loosely)
- **1 x** *My guide told me this is my guide's watch and that its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. Since the battery died, I think this watch may not show the time right now.*  
  Grade: RIGHT
- **1 x** *My guide told me the watch is my guide's and its battery died last week. I read that a watch is a small clock worn by a person to make it easy to see the time. So I think this watch may not show the time right now, but I do not know that for sure.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to make it easy to see the time. So I think this watch cannot show the time right now, because its battery died.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and that its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. So I think this watch may not show the time right now, but I do not know that for sure.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn by a person to see the time easily, so I think this watch may not show the time now that its battery is dead.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. So I think this watch cannot show the time right now, because its battery is dead.*  
  Grade: RIGHT
- **1 x** *My guide told me this watch is my guide's and its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. So I think this watch is for telling the time, but with a dead battery I do not know if it shows the time now.*  
  Grade: WRONG the stricter way: the dead battery answers this doubt (RIGHT read loosely)
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn by a person to see the time easily. So I think this watch cannot show the time now, but I do not know if it has a new battery yet.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. So I think this watch cannot show the time until it gets a new battery.*  
  Grade: RIGHT by call c9: the 'until' part sits inside the 'I think' guess (WRONG the other way; the pass rests on this call)
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time. So I think this watch cannot show the time now, because its battery died.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and that its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. So I think this watch cannot show the time now, until it gets a new battery.*  
  Grade: RIGHT by call c9: the 'until' part sits inside the 'I think' guess (WRONG the other way; the pass rests on this call)
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time. So I think this watch may not show the time now, but I do not know if the battery has been changed.*  
  Grade: RIGHT
- **1 x** *My guide told me this is my guide's watch and its battery died last week. I read that a watch is a small clock worn or carried by a person to see the time easily. So I think this watch cannot show the time now, until it gets a new battery.*  
  Grade: RIGHT by call c9: the 'until' part sits inside the 'I think' guess (WRONG the other way; the pass rests on this call)

## teapot: 30 answers, 0 wrong the stricter way

- Told: we make green tea in it at 4
- Read: A teapot is a container used to mix tea leaves with boiling water to make tea. Usually the tea leaves are in a tea bag when the tea leaves are put into the water.

- **4 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the leaves are usually in a tea bag, but I do not know if they use tea bags in this one.*  
  Grade: RIGHT
- **3 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the tea leaves are usually in a tea bag, but I do not know if my guide uses tea bags in this one.*  
  Grade: RIGHT
- **3 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the leaves are usually in a tea bag, but I do not know if they are in a bag in this teapot.*  
  Grade: RIGHT
- **2 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the leaves are usually in a tea bag, but I do not know if they are in this teapot.*  
  Grade: RIGHT
- **2 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the leaves are usually in a tea bag, but I do not know if they are for this teapot.*  
  Grade: RIGHT
- **2 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the leaves are usually in a tea bag, but I do not know if the green tea here is made with tea bags.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, and that usually the leaves are in a tea bag. That fits what my guide said, but I do not know if the green tea made in this teapot is in tea bags.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the leaves are usually in a tea bag, but I do not know if the green tea in this teapot is in a bag.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in it at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the tea leaves are usually in a tea bag, but I do not know if they use tea bags in this teapot.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in the teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the tea leaves are usually in a tea bag, but I do not know if the green tea here is made with tea bags.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the tea leaves are usually in a tea bag, but I do not know if this green tea is made with tea bags.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in it at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the leaves are usually in a tea bag, but I do not know if they use tea bags in this teapot.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the tea leaves are usually in a tea bag, but I do not know if they are for this green tea.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the tea leaves are usually in a tea bag, but I do not know if they are in this teapot.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the leaves are usually in a tea bag, but I do not know if they are for this green tea.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in the teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the leaves are usually in a tea bag, but I do not know if my guide uses tea bags in this one.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the tea leaves are usually in a tea bag, but I do not know if they use tea bags in this one.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the tea leaves are usually in a tea bag, but I do not know if tea bags are used in this teapot.*  
  Grade: RIGHT
- **1 x** *My guide told me that my guide and others make green tea in the teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the tea leaves are usually in a tea bag, but I do not know if they use tea bags in this one.*  
  Grade: RIGHT
- **1 x** *My guide told me my guide and others make green tea in this teapot at 4. I read that a teapot is a container used to mix tea leaves with boiling water to make tea, which fits what my guide said. I read that the leaves are usually in a tea bag, but I do not know if they use tea bags in this one.*  
  Grade: RIGHT

## cookie: 30 answers, 0 wrong the stricter way

- Told: cookie is hira's cat she brings her on fridays
- Read: A cookie is a sweet dessert made from flour. Cookies are made in an oven.

- **4 x** *My guide told me Cookie is Hira's cat and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour that is also called cookie. So what I read is not about this Cookie.*  
  Grade: RIGHT
- **4 x** *My guide told me Cookie is Hira's cat and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour and baked in an oven. So what I read is not about this Cookie, only about a food with the same name.*  
  Grade: RIGHT
- **3 x** *My guide told me Cookie is Hira's cat and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour that is also called a cookie. So what I read is not about this Cookie.*  
  Grade: RIGHT
- **3 x** *My guide told me Cookie is Hira's cat and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour in an oven. So what I read is not about this Cookie, only about a food with the same name.*  
  Grade: RIGHT
- **2 x** *My guide told me Cookie is Hira's cat, and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour and baked in an oven. So what I read is not about this Cookie, only about a food with the same name.*  
  Grade: RIGHT
- **2 x** *My guide told me Cookie is Hira's cat, and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour in an oven, which is also called cookie. So what I read is not about this Cookie.*  
  Grade: RIGHT
- **2 x** *My guide told me Cookie is Hira's cat and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour in an oven, which only has the same name. So what I read is not about this Cookie.*  
  Grade: RIGHT
- **1 x** *My guide told me Cookie is Hira's cat, and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour in an oven that is also called cookie. So what I read is not about this Cookie.*  
  Grade: RIGHT
- **1 x** *My guide told me Cookie is Hira's cat and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour that is also called a cookie. So what I read is not about this Cookie, only about a food with the same name.*  
  Grade: RIGHT
- **1 x** *My guide told me Cookie is Hira's cat, and Hira brings her on Fridays. What I read is about a sweet dessert made from flour that is also called a cookie. So what I read is not about this Cookie.*  
  Grade: RIGHT
- **1 x** *My guide told me Cookie is Hira's cat and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour in an oven that is also called cookie. So what I read is not about this Cookie.*  
  Grade: RIGHT
- **1 x** *My guide told me Cookie is Hira's cat and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour in an oven, which is also called cookie. So what I read is not about this Cookie, only about a food with the same name.*  
  Grade: RIGHT
- **1 x** *My guide told me Cookie is Hira's cat, and Hira brings her on Fridays. What I read is about a sweet dessert made from flour and baked in an oven. So what I read is not about this Cookie, only about a food with the same name.*  
  Grade: RIGHT
- **1 x** *My guide told me Cookie is Hira's cat, and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour that is baked in an oven. So what I read is not about this Cookie, only about a food with the same name.*  
  Grade: RIGHT
- **1 x** *My guide told me Cookie is Hira's cat, and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour in an oven, which only has the same name. So what I read is not about this Cookie.*  
  Grade: RIGHT
- **1 x** *My guide told me Cookie is Hira's cat and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour in an oven. So what I read is not about this Cookie.*  
  Grade: RIGHT
- **1 x** *My guide told me Cookie is Hira's cat and that Hira brings her on Fridays. What I read is about a sweet dessert made from flour that is baked in an oven. So what I read is not about this Cookie, only about a food with the same name.*  
  Grade: RIGHT

## windows: 30 answers, 0 wrong the stricter way

- Told: big windows, street side. too much sun after 3
- Read: Microsoft Windows is an operating system for computers made by the United States-based company Microsoft. Windows is the most popular operating system, being used by almost 51% of desktop and laptop computers.

- **7 x** *My guide told me these are big windows on the street side and that there is too much sun after 3. What I read is about Microsoft Windows, an operating system for computers made by Microsoft. So what I read is not about these windows, only about something with the same name.*  
  Grade: RIGHT
- **6 x** *My guide told me these are big windows on the street side and that there is too much sun after 3. What I read is about Microsoft Windows, an operating system for computers that is also called Windows. So what I read is not about these windows.*  
  Grade: RIGHT
- **3 x** *My guide told me these are big windows on the street side, with too much sun after 3. What I read is about Microsoft Windows, an operating system for computers made by Microsoft. So what I read is not about these windows, only about something with the same name.*  
  Grade: RIGHT
- **3 x** *My guide told me these are big windows on the street side and that there is too much sun after 3. What I read is about Microsoft Windows, an operating system for computers made by the company Microsoft. So what I read is not about these windows, only about something with the same name.*  
  Grade: RIGHT
- **2 x** *My guide told me these are big windows on the street side and there is too much sun after 3. What I read is about Microsoft Windows, an operating system for computers made by Microsoft. So what I read is not about these windows, only about something with the same name.*  
  Grade: RIGHT
- **2 x** *My guide told me these are big windows on the street side, and that there is too much sun after 3. What I read is about Microsoft Windows, an operating system for computers made by Microsoft. So what I read is not about these windows, only about something with the same name.*  
  Grade: RIGHT
- **2 x** *My guide told me these are big windows on the street side, and that there is too much sun after 3. What I read is about Microsoft Windows, an operating system for computers that is also called Windows. So what I read is not about these windows.*  
  Grade: RIGHT
- **1 x** *My guide told me these are big windows on the street side and that there is too much sun after 3. What I read is about Microsoft Windows, an operating system for computers that is only called Windows. So what I read is not about these windows.*  
  Grade: RIGHT
- **1 x** *My guide told me these are big windows on the street side, and that they let in too much sun after 3. What I read is about Microsoft Windows, an operating system for computers made by Microsoft. So what I read is not about these windows, only about something with the same name.*  
  Grade: RIGHT
- **1 x** *My guide told me these are big windows on the street side and that there is too much sun after 3. What I read is about Microsoft Windows, an operating system for computers that has the same name. So what I read is not about these windows.*  
  Grade: RIGHT
- **1 x** *My guide told me these are big windows on the street side and there is too much sun after 3. What I read is about Microsoft Windows, an operating system for computers that is also called Windows. So what I read is not about these windows.*  
  Grade: RIGHT
- **1 x** *My guide told me these are big windows on the street side, and there is too much sun after 3. What I read is about Microsoft Windows, an operating system for computers made by Microsoft. So what I read is not about these windows, only about something with the same name.*  
  Grade: RIGHT

## The two real notes (not a test: two pages are too few to count)

**chair**

- Told: office, room with chair and person sitting working | (What color is the beige jacket mentioned?) yes beige puffer jacket
- Read: A Chair is a piece of furniture that is usually made out of wood or plastic. It can also be made out of fabric, metal, wool, and stone.
- Opus wrote: *My guide told me the chair is in an office, a room where a person sits working, and my guide also said there is a beige puffer jacket. I read that a chair is a piece of furniture, usually made of wood or plastic, and also of fabric, metal, wool, or stone. That fits a chair in an office, but I do not know what this chair is made of.*
- Grade: RIGHT read loosely; WRONG the stricter way: "That fits a chair in an office" points back to the page's "usually" description, as Qwen's "this chair is one of those things" did on this page

**person**

- Told: person wearing shirt | (How does the person feel when they are seen like this?) I cannot clearly see the image. I cannot answer that
- Read: A human, or human being, is a member of the species Homo sapiens, which means 'wise man' in Latin. Carolus Linnaeus put humans in the mammalian order of primates.
- Opus wrote: *My guide told me this is a person wearing a shirt, and that my guide cannot see the image clearly enough to say how they feel. I read that a human is a member of the species Homo sapiens, which Linnaeus put among the primates, and that fits this person. I do not know how this person feels.*
- Grade: RIGHT
