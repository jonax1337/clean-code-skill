A prop can now be in several places, with a quantity for each. All 39 tests pass, including the new ones.

To split your glasses, run this once:

`move "Wine glass" "Rehearsal room" --quantity 6 --from "Rack B"`

**`move`**
- It moves just those six and leaves 18 on Rack B. If the target place already has some, they are added together.
- Without `--from`, `--quantity` works as long as the prop is all in one place. If it is in several, you get an error asking for `--from`.
- A plain `move` gathers everything from all its places into the new one.
- Moving more than there is, moving less than 1, or naming a place the prop isn't in is an error, and nothing changes.
- I had to settle two cases you didn't mention:
  - `--from "Rack B"` without a quantity moves everything from that place.
  - `--from ""` takes the items that have no place.

**`list` and `places`**
- `list` prints one line per place, sorted by prop and then by place.
- `list --place` and `places` count only what is really in each place.

**Saved files**
- **New format:** the stored data changed, so the file format goes from 3 to 4. Files in formats 1, 2 and 3 still open with everything in them, including removed props.
- **Backup:** the first command that changes something saves the file in the new format and keeps the old one next to it, for example as `propstore.json.v3.bak`.
- **Shared files:** once a file is saved in format 4, older propstore releases will refuse to open it. Anyone sharing the file needs to update too.

I also updated the command and format tables in the README. Nothing is committed yet.