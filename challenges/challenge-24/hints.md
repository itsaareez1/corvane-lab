# Hints for Range Challenge 24

Read one hint at a time. Each gives away a little more.

1. Take the four questions in order, for every service. Can `wh-temp`
   change the service itself (`DC`)? Its registry key? Its program?
   Create a file that Windows would try first?
2. Compare group numbers to the last digit. Two of them are easy to
   mix up. `BU` is the Users group, `AU` is Authenticated Users.
3. In an access list, order matters. A `D` entry that comes first and
   fits you wins over an `A` entry after it.
4. An unquoted path only matters if you can create a file in one of
   the folders above the program.
5. A service that never starts never runs anything.
6. There are four, and each one uses a different method.
