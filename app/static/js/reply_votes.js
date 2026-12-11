
async function voteReply(replyId, isLike) {
    try {
        const response = await fetch(`/api/replies/${replyId}/vote`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            credentials: "same-origin",
            body: JSON.stringify({ is_like: isLike })
        });

        if (!response.ok) {
            if (response.status === 401) {
                window.location.href = "/login";
                return;
            }

            const error = await response.json().catch(() => null);
            alert(error?.detail || "Could not submit your vote.");
            return;
        }

        const data = await response.json();

        document.getElementById(`likes-${replyId}`).textContent = data.likes;
        document.getElementById(`dislikes-${replyId}`).textContent = data.dislikes;

        const buttons = document.querySelectorAll(
            `button[onclick^="voteReply(${replyId},"]`
        );

        buttons.forEach(button => {
            const isLikeButton = button.getAttribute("onclick").endsWith("true)");
            const active = data.my_vote === isLikeButton;

            button.classList.toggle(
                isLikeButton ? "btn-primary" : "btn-danger",
                active
            );
            button.classList.toggle(
                isLikeButton ? "btn-outline-primary" : "btn-outline-danger",
                !active
            );
        });
    } catch (error) {
        alert("Network error. Please try again.");
    }
}
