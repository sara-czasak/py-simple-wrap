# Malfunctioning Gumball Machine with Easy Colors and Easy Lists 

Combine **Easy Colors** and **Easy Lists** to get different colored gumballs from a gumball machine and organize them into different chunks.

## What we are building 

A program that asks users to give a `gumballs_requested` input, which represents the number of gumballs they want out of the machine. Program will use `random_hex_color` to generate the colors of each individual gumball. The program will then "malfunction" and produce `gumballs_created` number of gumballs instead, the incorrect amount. Program will then prompt user to break the batch into manageable sizes, which will be done using `chunk_list`.


Create `gumball.py`:

```python
from py_simple import chunk_list, random_hex_color

gumballs_requested = int(input('How many gumballs would you like?: '))
gumballs_created = gumballs_requested * 10
gumball_batch = [random_hex_color() for gumball in range(gumballs_created)]

print(f'Oh no! The gumball machine malfunctioned, leaving you with {gumballs_created} gumballs instead! :(')
print('Let\'s fix this issue by breaking the batch into different chunks!')
chunk_size = int(input('How many gumbballs should be in each chunk?: '))

split_gumballs = chunk_list(gumball_batch, chunk_size)
print(f'Now the batch has been split into {len(split_gumballs)} chunks!')
print('Let\'s see what colored gumballs are in each chunk:')
for i in range(len(split_gumballs)):
    print(f'Chunk #{i}: {split_gumballs[i]}')
```

Example output:

```
How many gumballs would you like?: 3
Oh no! The gumball machine malfunctioned, leaving you with 30 gumballs instead! :(
Let's fix this issue by breaking the batch into different chunks!
How many gumbballs should be in each chunk?: 6
Now the batch has been split into 5 chunks!
Let's see what colored gumballs are in each chunk:
Chunk #0: ['#357AEA', '#9A7397', '#637158', '#302BC9', '#E2565E', '#A087EC']
Chunk #1: ['#389CD3', '#C09677', '#2308DC', '#553086', '#1EE747', '#222BA4']
Chunk #2: ['#2170B6', '#47B556', '#337482', '#1B009F', '#EB966C', '#9D5EDB']
Chunk #3: ['#D449D7', '#CBFAC9', '#3EA30B', '#E55B8D', '#A687A1', '#054D80']
Chunk #4: ['#B9E511', '#F69271', '#5873A5', '#7AF98B', '#965F7F', '#B23DC0']
```

## What happened?
1. `random_hex_color()` generated random hex codes to represent the unique colors of each gumball produced by the machine.
2. `chunk_list(gumball_batch, chunk_size)` split the total number of gumballs into smaller batches, which returned a list containing lists of hex codes (each representing a gumball).

## Why use these helpers?
Writing the boilerplate code to generate a random hex code takes significantly more time than using `py-simple-wrap`'s dedicated `random_hex_color()` function. Additionally, using the `chunk_list()` function from `Easy Lists` provides a faster way to split lists into chunks of a specified size. 
