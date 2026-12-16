# -*- coding: utf-8 -*-

mystr = input('enter a string:')

if 'E' in mystr:
  print('Yes')
else:
  print ('No')

"""`.lower()` converts the text to lowercase, so "E" and "e" are treated the same."""

mystr = input('enter a string:')

if 'e' in mystr.lower():
  print('Yes')
else:
  print ('No')