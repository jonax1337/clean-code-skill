//! The one-line format shared by the pager gateway and the journal (see docs/gateway.md).

use crate::alert::{Alert, Reference};
use crate::error::Error;
use crate::escape::{escape, escape_char, unescape};

/// The gateway drops longer frames. The limit is in bytes and includes the line feed.
const MAX_FRAME_BYTES: usize = 160;
const LINE_FEED_BYTES: usize = 1;
const CUT_MARK: char = '…';

/// The frame of an alert, without the line feed that ends it.
///
/// A text that does not fit into the frame is cut and ends in `…`.
pub fn encode(reference: Reference, alert: &Alert) -> String {
    let prefix = format!("[{}] {}: ", alert.severity(), alert.device());
    let suffix = format!(" {reference}");
    let room = MAX_FRAME_BYTES - LINE_FEED_BYTES - prefix.len() - suffix.len();
    format!("{prefix}{}{suffix}", escape_within(alert.text(), room))
}

/// The escaped text in at most `max_bytes`, cut between characters.
fn escape_within(text: &str, max_bytes: usize) -> String {
    let escaped = escape(text);
    if escaped.len() <= max_bytes {
        return escaped;
    }
    let mut cut = String::with_capacity(max_bytes);
    for piece in text.chars().map(escape_char) {
        if cut.len() + piece.len() + CUT_MARK.len_utf8() > max_bytes {
            break;
        }
        cut.push_str(&piece);
    }
    cut.push(CUT_MARK);
    cut
}

/// Reads a frame back into the alert and its reference.
pub fn decode(frame: &str) -> Result<(Reference, Alert), Error> {
    let malformed = || Error::MalformedFrame(frame.to_string());
    let (severity, rest) = frame
        .strip_prefix('[')
        .and_then(|rest| rest.split_once("] "))
        .ok_or_else(malformed)?;
    let (device, rest) = rest.split_once(": ").ok_or_else(malformed)?;
    let (text, reference) = rest.rsplit_once(' ').ok_or_else(malformed)?;
    let text = unescape(text).ok_or_else(malformed)?;
    let alert = Alert::new(severity.parse()?, device, &text)?;
    Ok((reference.parse()?, alert))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::alert::Severity;

    #[test]
    fn frames_have_severity_device_text_and_reference() {
        let alert = Alert::new(Severity::Crit, "freezer-3", "Door open for 5 min").unwrap();
        assert_eq!(
            encode(Reference::FIRST, &alert),
            "[CRIT] freezer-3: Door open for 5 min #0001"
        );
    }

    #[test]
    fn frames_read_back() {
        for text in ["Door open", "see #0007: again", "two\nlines", r"\\nas\cold"] {
            let alert = Alert::new(Severity::Warn, "room-1", text).unwrap();
            let frame = encode(Reference::FIRST, &alert);
            assert_eq!(decode(&frame).unwrap(), (Reference::FIRST, alert));
        }
    }

    #[test]
    fn a_cut_never_splits_a_character_or_an_escape() {
        for unit in ["ü", "🧊", "\n", "\\"] {
            for shift in 1..5 {
                let text = format!("{}{}", "a".repeat(shift), unit.repeat(200));
                let alert = Alert::new(Severity::Crit, "freezer-3", &text).unwrap();
                let frame = encode(Reference::FIRST, &alert);
                assert!(frame.len() < MAX_FRAME_BYTES, "{frame}");
                let (_, shown) = decode(&frame).unwrap();
                let kept = shown.text().strip_suffix(CUT_MARK).unwrap();
                assert!(text.starts_with(kept), "{frame}");
            }
        }
    }

    #[test]
    fn malformed_frames_are_rejected() {
        for frame in [
            "",
            "CRIT freezer-3: Door open #0001",
            "[LOUD] freezer-3: Door open #0001",
            "[CRIT] freezer-3 Door open #0001",
            "[CRIT] freezer-3: Door open",
            r"[CRIT] freezer-3: Door \open #0001",
        ] {
            assert!(decode(frame).is_err(), "{frame}");
        }
    }
}
