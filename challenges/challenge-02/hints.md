# Hints for Range Challenge 2

Try the challenge without hints first. Open one hint at a time.

<details>
<summary>Hint 1</summary>

Nmap prints a summary line at the very end of the scan. It tells you
how many hosts were up. Your Kali container counts too, because it
has an address in the DMZ.
</details>

<details>
<summary>Hint 2</summary>

Compare each address Nmap found with the lab's address plan in
`lab/compose.yaml`. Every container there has a fixed address. One
address in the scan isn't in the file.
</details>

<details>
<summary>Hint 3</summary>

Docker gives each network a gateway address, and it puts that
address on your own computer (or on Docker Desktop's hidden VM).
Docker usually picks the first address in the subnet. Look at the
name Nmap shows next to it, too.
</details>
