//! The one-line format shared by the pager gateway and the journal (see docs/gateway.md).

use crate::alert::{Alert, Reference};
use crate::error::Error;
use crate::escape::{escape, unescape};

/// The frame of an alert, without the line feed that ends it.
pub fn encode(reference: Reference, alert: &Alert) -> String {
    format!(
        "[{}] {}: {} {}",
        alert.severity(),
        alert.device(),
        escape(alert.text()),
        reference
    )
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
