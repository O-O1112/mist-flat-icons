use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};

use corona_core::{app_icons, crpack, lvgl};
use serde::Deserialize;

#[derive(Deserialize)]
struct BuildEntry {
    key: String,
    png: String,
    dest: String,
}

#[derive(Deserialize)]
struct BuildMap {
    xmb10p: Vec<BuildEntry>,
    xmb11: Vec<BuildEntry>,
    canopus_png: String,
}

fn save_rgba_png(path: &Path, width: u32, height: u32, rgba: &[u8]) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(|e| e.to_string())?;
    }
    let file = fs::File::create(path).map_err(|e| e.to_string())?;
    let mut enc = png::Encoder::new(file, width, height);
    enc.set_color(png::ColorType::Rgba);
    enc.set_depth(png::BitDepth::Eight);
    let mut writer = enc.write_header().map_err(|e| e.to_string())?;
    writer.write_image_data(rgba).map_err(|e| e.to_string())?;
    Ok(())
}

fn build_device_pack(
    root: &Path,
    device: &str,
    entries: &[BuildEntry],
    canopus_png_bytes: &[u8],
) -> Result<PathBuf, String> {
    let png_root = root.join("build").join("pngs");
    let tpl_root = root.join("assets").join("templates").join(device);
    let dec_root = root.join("build").join("decoded").join(device);

    let mut replacements: BTreeMap<String, Vec<u8>> = BTreeMap::new();
    for item in entries {
        let png_bytes = fs::read(png_root.join(&item.png))
            .map_err(|e| format!("read {}: {e}", item.png))?;
        let tpl_bytes = fs::read(tpl_root.join(&item.dest))
            .map_err(|e| format!("read template {}: {e}", item.dest))?;

        let encoded = lvgl::encode_png_to_template_with_filter(
            &png_bytes,
            &tpl_bytes,
            true,
            lvgl::ResizeFilter::Lanczos3,
        )
        .map_err(|e| format!("encode {} ({device}): {e}", item.key))?;

        // Verify LVGL binary decodes cleanly back to RGBA pixels
        let (info, img) = lvgl::decode_to_rgba(&encoded.bytes)
            .map_err(|e| format!("decode verify {} ({device}): {e}", item.key))?;
        save_rgba_png(
            &dec_root.join(format!("{}.png", item.key)),
            u32::from(info.width),
            u32::from(info.height),
            img.as_raw(),
        )?;

        replacements.insert(item.dest.clone(), encoded.bytes);
    }

    // Also include matching Canopus Manager icon
    let canopus_bin = app_icons::encode_detailed(canopus_png_bytes, None, true, false, true)
        .map_err(|e| format!("encode canopusIcon: {e}"))?;
    replacements.insert(app_icons::CANOPUS_DESTINATION.to_string(), canopus_bin.bytes);

    let mappings = vec![
        crpack::Mapping {
            source: "/resource/app/".to_string(),
            destination: "app/".to_string(),
        },
        crpack::Mapping {
            source: app_icons::CANOPUS_SOURCE.to_string(),
            destination: app_icons::CANOPUS_DESTINATION.to_string(),
        },
    ];

    let desc = "晨雾纯平（Mist Flat）：基于 Xiaomi 官方原图几何提取重塑的明亮粉彩纯平免费开源图标包，适配手环 10 Pro 与手环 11 系列。";
    let pack_bytes = crpack::build_crpack_with_mappings(
        &crpack::PackOptions {
            theme_id: "mistflat",
            name: "晨雾纯平",
            version: Some("1.0.0"),
            version_code: Some(1),
            author: Some("O-O1112"),
            description: Some(desc),
            target: Some(device),
            replacements: &replacements,
        },
        &mappings,
        &[],
    )?;

    // Strictly re-parse archive via corona_core to ensure CRPack v1 compliance
    let parsed = crpack::validate_crpack(&pack_bytes)?;
    if parsed.replacements.len() != replacements.len() {
        return Err("packed replacement count mismatch".into());
    }

    let out_dir = root.join("dist");
    fs::create_dir_all(&out_dir).map_err(|e| e.to_string())?;
    let out_path = out_dir.join(format!("mist_flat-{device}.crpack"));
    fs::write(&out_path, &pack_bytes).map_err(|e| e.to_string())?;
    println!(
        "Built {} ({} bytes, {} resources verified)",
        out_path.display(),
        pack_bytes.len(),
        parsed.replacements.len()
    );
    Ok(out_path)
}

fn main() -> Result<(), String> {
    let manifest_dir = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let root = manifest_dir
        .parent()
        .and_then(Path::parent)
        .ok_or("cannot locate project root")?;
    let map_bytes = fs::read(root.join("build").join("pngs").join("build_map.json"))
        .map_err(|e| format!("read build_map.json: {e}"))?;
    let build_map: BuildMap =
        serde_json::from_slice(&map_bytes).map_err(|e| format!("parse build_map.json: {e}"))?;
    let canopus_png = fs::read(root.join("build").join("pngs").join(&build_map.canopus_png))
        .map_err(|e| format!("read canopus_manager.png: {e}"))?;

    build_device_pack(root, "xmb10p", &build_map.xmb10p, &canopus_png)?;
    build_device_pack(root, "xmb11", &build_map.xmb11, &canopus_png)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn pack_metadata_validates() {
        crpack::validate_pack_metadata(
            "mistflat",
            "晨雾纯平",
            Some("1.0.0"),
            Some(1),
            Some("O-O1112"),
            Some("Mist Flat icon pack"),
            Some("xmb10p"),
        )
        .expect("metadata should validate");
    }
}
