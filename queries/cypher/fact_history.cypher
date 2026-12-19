// Every value a slot has held, newest first. Nothing is overwritten.
MATCH (f:Fact {slot: $slot})
RETURN f.version AS version, f.value AS value, f.writer AS writer, f.file AS file, f.line AS line
ORDER BY version DESC
