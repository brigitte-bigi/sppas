------------------------------------------------------------------------------

program:    classphones
author:     Brigitte Bigi
contact:    develop@sppas.org
date:       2026-12-18
version:    2.5
copyright:  Copyright (C) 2017-2026 Brigitte Bigi
license:    GNU Public License version 3 or any later version
brief:      SPPAS plugin to create tiers with the classification of phonemes.

This plugin allows creating annotations of the classification of phonemes:
class, place of articulation, manner of articulation, phonation, etc.
The classification is saved in a new file. Here is the list of tiers that
will be created:
 - Class: whether the phoneme is a vowel or a consonant
 - Height: open, open-mid, close, etc. of vowels
 - Backness: front, back, etc. of vowels
 - Roundness: whether the vowel is rounded or unrounded
 - Manner of articulation: in which way the sound is produced
 - Place of articulation:  where the major constriction happens inside the
   vocal tract
 - Phonation: whether the phoneme is voiced or unvoiced
 - Location: whether the consonant is oral or nasal
 - Position: central, front, back, etc. of a consonant
 - Airstream: whether the consonant is pulmonic or non-pulmonic

A file with time-aligned phonemes is required: it's a file including a tier
with name "PhonAlign" based on the SPPAS-SAMPA phonemes encoding.

This plugin is using a classification file (phonemes.csv) in order to convert
the phonemes into each class, which is a column in the file.
This file is available in the plugin directory and can be easily modified.

New in version 2.5: the plugin was updated for SPPAS 5 and it is executed
with the Python of SPPAS. SPPAS is found from the location of the plugin: the SPPAS environment
variable is no longer used.
The encoding of two phonemes of the classification file was fixed: O: and i:.

------------------------------------------------------------------------------

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <http://www.gnu.org/licenses/>.

------------------------------------------------------------------------------
