/// Writes the text on one line, as the gateway expects it.
pub fn escape(text: &str) -> String {
    text.chars().map(escape_char).collect()
}

/// One character as it is written in a frame. Cutting inside the result breaks the escape.
pub fn escape_char(c: char) -> String {
    match c {
        '\\' => "\\\\".to_string(),
        '\n' => "\\n".to_string(),
        '\r' => "\\r".to_string(),
        _ => c.to_string(),
    }
}

/// The original text, or `None` when a backslash does not start a known escape.
pub fn unescape(escaped: &str) -> Option<String> {
    let mut text = String::with_capacity(escaped.len());
    let mut chars = escaped.chars();
    while let Some(c) = chars.next() {
        if c != '\\' {
            text.push(c);
            continue;
        }
        text.push(match chars.next()? {
            '\\' => '\\',
            'n' => '\n',
            'r' => '\r',
            _ => return None,
        });
    }
    Some(text)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn escaped_text_reads_back() {
        for text in ["plain", "a\nb\r\n", r"C:\new\reports", "−18 °C → −9 °C"] {
            assert_eq!(unescape(&escape(text)).as_deref(), Some(text));
        }
    }

    #[test]
    fn unknown_escapes_are_rejected() {
        assert_eq!(unescape(r"a\tb"), None);
        assert_eq!(unescape("a\\"), None);
    }
}
