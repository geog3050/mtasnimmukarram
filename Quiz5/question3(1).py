# -*- coding: utf-8 -*-

list1 = [2, 8, 64, 16, 32, 4, 16, 8]

duplicates = []
for value in list1:
  if list1.count(value) > 1:
    print('The list provided contains duplicate values.')
  else:
    print('The list provided does not contain duplicate values.')

list2 = [2, 8, 64, 16, 32, 4, 16, 8]

duplicates = []
for value in list2:
  if list2.count(value) > 1:
    duplicates.append(value) # I added this because it writes it for every number the code above.
    #collect duplicates


if duplicates:
  print('The list provided contains duplicate values.')
else:
  print('The list provided does not contain duplicate values.')

