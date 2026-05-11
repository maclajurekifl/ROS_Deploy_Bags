# ROS_Deploy_Bags

ROS 2 bag dataset for the SLAM workspaces
[`ROS_Deploy`](https://github.com/maclajurekifl/ROS_Deploy) (Humble) and
[`ROS_Deploy_Foxy`](https://github.com/maclajurekifl/ROS_Deploy_Foxy).

The bags themselves (≈ 2.4 GB total) are hosted on **Zenodo** — see
[§ Download](#download) below. This repository only carries:

- Per-session **`metadata.yaml`** (topics, message counts, durations).
- A [download script](scripts/download_bags.sh) that fetches the bags from Zenodo.
- This README documenting sensor setup and recording context.

## Dataset summary

All four sessions were recorded with the same robot platform:

| Sensor | Topic | Type | Notes |
|--------|-------|------|-------|
| Livox MID360 LiDAR | `/livox/lidar` | `sensor_msgs/msg/PointCloud2` | Cloud frame `livox_frame` |
| Livox MID360 IMU | `/livox/imu` | `sensor_msgs/msg/Imu` | Built-in IMU, ~150 Hz |
| Lord Microstrain 3DM-GX5-25 IMU | `/imu/data` | `sensor_msgs/msg/Imu` | Higher-quality IMU, ~40 Hz |
| Microstrain magnetometer | `/mag` | `sensor_msgs/msg/MagneticField` | – |
| TF | `/tf`, `/tf_static` | `tf2_msgs/msg/TFMessage` | Static extrinsics only (no live TF in these recordings) |

### Per-session breakdown

| Session | Duration | Total msgs | LiDAR scans | Livox IMU | GX5 IMU | Mag |
|---------|----------|-----------:|------------:|----------:|--------:|----:|
| **session_01** | 205.08 s | 49,376 | 2,051 | 30,045 | 8,846 | 8,432 |
| **session_02** | 207.63 s | 54,828 | 2,075 | 33,690 | 10,015 | 9,046 |
| **session_03** | 152.21 s | 41,768 | 1,522 | 24,832 | 7,966 | 7,446 |
| **session_04** | 185.89 s | 49,042 | 1,857 | 30,493 | 8,491 | 8,199 |

Storage format: `rosbag2` v5, **sqlite3** (`.db3`).

## Download

The bags live on Zenodo (DOI will appear here once uploaded):

> **DOI:** `10.5281/zenodo.<RECORD_ID>` — *to be filled in after upload*

### Option A — `scripts/download_bags.sh`

After the Zenodo record exists, edit `scripts/download_bags.sh` and set
`ZENODO_RECORD_ID=<id>`, then:

```bash
git clone https://github.com/maclajurekifl/ROS_Deploy_Bags.git
cd ROS_Deploy_Bags
bash scripts/download_bags.sh                # fetches all 4 sessions
bash scripts/download_bags.sh session_01     # fetches only session_01
```

Bags are downloaded into `~/bags/<session>/`.

### Option B — directly from Zenodo

Click the **Download all** button on the Zenodo record, or fetch individual
files. Each `<session>_0.db3` belongs in a directory next to its corresponding
`metadata.yaml`:

```
~/bags/
├── session_01/
│   ├── metadata.yaml      # from this repo
│   └── session_01_0.db3   # from Zenodo
├── session_02/
│   ├── metadata.yaml
│   └── session_02_0.db3
├── session_03/...
└── session_04/...
```

## Replay

With either [`ROS_Deploy`](https://github.com/maclajurekifl/ROS_Deploy) (Humble) or
[`ROS_Deploy_Foxy`](https://github.com/maclajurekifl/ROS_Deploy_Foxy) built:

```bash
ros2 launch ros_project_bringup launch_slam.launch.py    # FAST-LIO (default)
# in a second terminal:
ros2 bag play ~/bags/session_01 --clock
```

See the SLAM workspace READMEs for tuning and switching between FAST-LIO and PCL NDT.

## Licence

Data is released under **Creative Commons Attribution 4.0 International
(CC BY 4.0)** — see [`LICENSE`](LICENSE). You can share and adapt, but must
give appropriate credit.

## Citation

If you use this dataset in academic work, please cite both the dataset and
the SLAM workspace:

```
@dataset{maclajurekifl_ros_deploy_bags,
  author = {Macla Jureki},
  title  = {ROS_Deploy_Bags: Livox MID360 + Microstrain GX5 dataset},
  year   = {2026},
  doi    = {10.5281/zenodo.<RECORD_ID>},
  url    = {https://doi.org/10.5281/zenodo.<RECORD_ID>}
}
```
