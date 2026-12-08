# Sources
The A200 model and wheel control settings were adapted from [Clearpath Husky](https://github.com/husky/husky/tree/729f8aa45ccd86fa33a05e07ef698c52c451cd9c). The upstream package declares BSD. The course changes cover Jetty ros2_control, wheel contact, and the LiDAR mount.

The HDL-32E layout comes from [Dataspeed velodyne_simulator](https://bitbucket.org/DataspeedInc/velodyne_simulator/src/3d0a21fa87c5bbfe3a6692e6fbe1176220989319/). The course revision uses a GPU LiDAR and a ROS point-cloud bridge. See [Dataspeed's notice](licenses/Dataspeed.txt).

The orchard is adapted from [Clearpath Simulator](https://github.com/clearpathrobotics/clearpath_simulator/tree/cabc660415ce610de11da702bcb8cf508e3f60bb). The world uses Jetty system names and a clear starting position between tree rows. See [Clearpath's license](licenses/Clearpath.txt). The installer fetches robot and terrain meshes directly from the specified upstream revisions.
