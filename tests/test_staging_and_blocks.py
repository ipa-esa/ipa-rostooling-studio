"""@ extension blocks in the node index, one definition per staged package, provenance forms and
Dockerfiles above the scanned folder."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import add_provenance  # noqa: E402
import build_node_index  # noqa: E402
import collect_deps  # noqa: E402
import extract_docker  # noqa: E402


def test_a_model_with_extension_blocks_is_read(tmp_path):
    model = tmp_path / "pkg.ros2"
    model.write_text('pkg:\n  artifacts:\n    n:\n      node: n\n      "@docker":\n        a: b\n'
                     .replace('"@docker"', "@docker"))
    nodes = list(build_node_index.extract_ros2_nodes(build_node_index.compose_yaml(str(model))))
    assert [(package, node) for package, _artifact, node, _ in nodes] == [("pkg", "n")]


def test_a_package_is_staged_once(tmp_path):
    model = tmp_path / "pkg.ros2"
    model.write_text(
        "pkg:\n  artifacts:\n    n:\n      node: n\n      subscribers:\n"
        "        pose:\n          type: \"geometry_msgs/msg/Pose\"\n"
        "        scan:\n          type: \"sensor_msgs/msg/LaserScan\"\n")
    case = tmp_path / "case"
    for _ in range(2):  # a second run finds its own trimmed copy and does the same
        collect_deps.collect([str(model)], str(case))
        assert collect_deps.duplicate_packages(str(case)) == {}
        common = (case / "common_msgs.ros").read_text()
        assert "\ngeometry_msgs:" in "\n" + common and "\nsensor_msgs:" not in "\n" + common
    assert add_provenance.is_copy(str(case / "common_msgs.ros"), ".ros2",
                                  {"file": "basic_msgs/common_msgs.ros"})


def test_provenance_comments_msg_fields_and_one_line_blocks(tmp_path):
    spec = tmp_path / "own.ros"
    spec.write_text("own_msgs:\n  msgs:\n    Wrap\n      message\n"
                    "        'sensor_msgs/msg/LaserScan' scan\n")
    package = tmp_path / "pkg.ros2"
    package.write_text("pkg:\n  artifacts:\n    n:\n      node: n\n      publishers:\n"
                       "        scan: { type: \"sensor_msgs/msg/LaserScan\" }\n")
    assert add_provenance.main([str(spec), str(package)]) == 0
    assert "scan # assets/roscommonobjects/nav2_msgs/sensor_msgs.ros" in spec.read_text()
    assert "} # assets/roscommonobjects/nav2_msgs/sensor_msgs.ros" in package.read_text()


def test_a_dockerfile_above_the_scanned_folder_is_read_when_named(tmp_path):
    (tmp_path / "Dockerfile").write_text("FROM ros:jazzy\n")
    deploy = tmp_path / "deploy"
    deploy.mkdir()
    (deploy / "compose.yaml").write_text("services:\n  a:\n    build:\n      context: ..\n")
    result = extract_docker.scan(str(deploy))
    service = result["compose_files"][0]["services"][0]
    assert service["dockerfile_ref"] == "../Dockerfile"
    assert [d["path"] for d in result["dockerfiles"]] == ["../Dockerfile"]
