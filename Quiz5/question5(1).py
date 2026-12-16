# -*- coding: utf-8 -*-

sites = [['Creek', 1.2], ['River', 3.5], ['Pond', 0.8], ['Lake', 2.6]]

deep = False # checking after the loop, so printing the message not for every time
for site in sites:
    if site[1] > 2:
      print(site[0], 'has a water depth of', site[1], 'meters.')
      deep = True

if not deep:
  print('No sites have water depths greater than 2 meters.')