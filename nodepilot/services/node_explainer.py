"""Build readable explanations from a node and its real graph connections."""

from dataclasses import dataclass

from ..data.node_guides import guide_for


@dataclass(frozen=True)
class SocketSummary:
    name: str
    direction: str
    description: str
    connections: tuple[str, ...]


@dataclass(frozen=True)
class NodeExplanation:
    title: str
    supported: bool
    purpose: str
    typical_use: str
    interaction: str
    inputs: tuple[SocketSummary, ...]
    outputs: tuple[SocketSummary, ...]


def _same_socket(left, right):
    try:
        return left is right or left == right
    except (ReferenceError, RuntimeError):
        return left is right


def _connection_text(link, direction):
    if direction == "INPUT":
        other_node = getattr(link, "from_node", None)
        other_socket = getattr(link, "from_socket", None)
        relation = "from"
    else:
        other_node = getattr(link, "to_node", None)
        other_socket = getattr(link, "to_socket", None)
        relation = "to"

    if other_node is None:
        return "connected"
    node_name = (
        getattr(other_node, "label", "")
        or getattr(other_node, "bl_label", "")
        or getattr(other_node, "name", "Node")
    )
    socket_name = getattr(other_socket, "name", "")
    if socket_name:
        return f"{relation} {node_name}: {socket_name}"
    return f"{relation} {node_name}"


def _summarize_sockets(node, tree, direction, guide):
    sockets = getattr(node, "inputs" if direction == "INPUT" else "outputs", ())
    links = getattr(tree, "links", ()) if tree is not None else ()
    result = []
    for socket in sockets:
        if direction == "INPUT":
            matching = [link for link in links if _same_socket(getattr(link, "to_socket", None), socket)]
        else:
            matching = [link for link in links if _same_socket(getattr(link, "from_socket", None), socket)]
        connections = tuple(_connection_text(link, direction) for link in matching)
        description = getattr(socket, "description", "") or (guide.socket_note(direction, getattr(socket, "name", "")) if guide else "")
        result.append(
            SocketSummary(
                name=getattr(socket, "name", "Socket"),
                direction=direction,
                description=description,
                connections=connections,
            )
        )
    return tuple(result)


def explain_node(node, tree=None):
    """Explain a Blender node using a guide and its current input/output links."""
    bl_idname = getattr(node, "bl_idname", "")
    guide = guide_for(bl_idname)
    title = (
        getattr(node, "label", "")
        or getattr(node, "bl_label", "")
        or getattr(node, "name", "Node")
    )
    if guide is None:
        purpose = "This node type does not have a NodePilot guide yet. Its sockets and current connections are listed below."
        typical_use = "Select a supported shader node for a written purpose and common-use example."
        interaction = "Socket connection names show which neighboring nodes currently feed or receive this node."
    else:
        purpose = guide.purpose
        typical_use = guide.typical_use
        interaction = guide.interaction

    return NodeExplanation(
        title=title,
        supported=guide is not None,
        purpose=purpose,
        typical_use=typical_use,
        interaction=interaction,
        inputs=_summarize_sockets(node, tree, "INPUT", guide),
        outputs=_summarize_sockets(node, tree, "OUTPUT", guide),
    )
