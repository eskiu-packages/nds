# Text

Gen 4 and Gen 5 message files in `<nds/text>`. Every function and type is also in the [API reference](api.md).

```eskiu
NdsCharmap map = nds_charmap_gen4();              // the Gen 4 character table
defer map.free();
NdsText t = nds_text_read(f.data, f.len, &map)?;      // Gen 4 or Gen 5, detected
defer t.free();
for (i in 0..t.count) {
    string s = t.text(i, NDS_TEXT_CONTROLS);  // "Hi {var:0101:1:0}!\nBye"
    printf("%d %s\n", i, s);
    free((*void)s);
}
```

`gen4_text_read` and `gen5_text_read` read one generation. Each message is a list of
`NdsTextItem`s: characters (Unicode code points), line breaks, the clear and scroll
codes of Gen 4, control codes with their command and arguments (text variables, colors,
sizes, waits) and codes with no character, so a tool can turn the codes into its own
markup. `t.text(i, mode)` writes a message as UTF-8, line breaks as `\n` (and `\r`, `\f`),
control codes in braces with `NDS_TEXT_CONTROLS` or left out with `NDS_TEXT_PLAIN`.
Gen 5 codes are Unicode. Gen 4 codes are game characters, turned into Unicode by a
character table. `nds_charmap_gen4()` gives the one the five games share, in Japanese and
in the European languages; it has no Korean. The icons of the bag's pockets and a few other
drawings have no Unicode character and come out as unknown codes, and the PK and MN glyphs
are U+2486 and U+2487, as in Gen 5. For another table, `nds_charmap_load(path)` and
`nds_charmap_read(data, len)` read a text with one `HHHH=c` line per code (four hex digits,
then one character in UTF-8) and skip any other line. Without a table (`null`), Gen 4
characters come out as unknown codes with their game code as the value, which `t.text`
writes as `\xHHHH`.

## Control codes

With `NDS_TEXT_CONTROLS` a control code is written as the Tallgrass tools write it: a name
and its arguments, in decimal, parted by colons.

| Written | Gen 4 command | What it does |
|---|---|---|
| `{icon:n}` | `0200` | draws an icon |
| `{pause:n}` | `0201` | waits n frames |
| `{notice:n}` | `0202` | gives a value to whoever shows the text |
| `{x:n}`, `{y:n}` | `0203`, `0204` | moves the pen |
| `{center}`, `{right}` | `0205`, `0206` | centers the text or aligns it to the right |
| `{color:n}` | `FF00` | changes the color; 255 goes back to the one before |
| `{size:n}` | `FF01` | changes the size: 100 is normal, 200 large |
| `{var:HHHH:n:m}` | `01xx`, `03xx`, `04xx`, `05xx`, `06xx`, `34xx` | inserts stored text n; the low byte of the command says what it is |
| `{command:HHHH:...}` | any other, and every Gen 5 one | |

A tool with its own markup reads the items instead: `value` is the command and `t.arg` gives
the arguments.
