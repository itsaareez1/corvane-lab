# A long address on a parcel label moved the parcel to another lane

## Permission

Public: the maker's advisory of 28 June 2027 describes this flaw in
`tagread` 2.3 and credits my firm. I found it during the engagement
at Corvane's Warehouse 1, and the maker and I agreed the date and the
level of detail. This write-up adds nothing that the advisory and
the corrected source don't show.

## Summary

A program that reads parcel labels at a sorting gate copied the
destination from the label into 32 bytes of memory without checking
its length. A destination of more than 31 letters overwrote the
number of the lane, and a longer one the function's return address.
Six of forty parcels went to the wrong lane on one morning. The
maker repaired it in version 2.4 within a week.

## Steps

1. Six parcels were sorted wrongly, and two more stopped the
   program. All eight had long destinations.
2. In the debugger, the lane's number held letters from the address.
   From the start of the text to the lane it is 32 bytes, and to the
   return address 56.
3. My first idea was wrong: I blamed the camera, because the bad
   scans came in a row. The bench copy of the program did the same
   with the scans replayed from files, so it was not the camera.
4. A label that I built on the bench (never on the belt) reached a
   function that only the maker's key should start. That made it a
   security flaw and no longer a sorting fault.

## Fix

The copy function now takes the size of the destination. Every
number from a label is checked where it is used, and a label that
fails goes to the manual lane. The maker also switched on the
compiler's protections. I replayed all forty scans and my own label
against 2.4, and ran a fuzzer for forty minutes.

## What I learned

To replay the input away from the machine before I blame the
machine. And to ring the maker before I write to them.
