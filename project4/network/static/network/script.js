const editButtons = document.querySelectorAll(".post-edit-btn");
const likeBtns = document.querySelectorAll(".like-btn");

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

editButtons.forEach(btn => {
    btn.addEventListener("click", e => {
        const target = e.target;
        const postId = btn.dataset.id;
        const postContainer = target.closest(".card");
        const postContent = postContainer.querySelector(".post-content");
        const initialContent = postContent.textContent;

        const textarea = document.createElement("textarea");
        textarea.className = "edit-post-input";
        textarea.rows = 5;
        textarea.cols = 25;
        textarea.value = initialContent;

        const saveBtn = document.createElement("button");
        saveBtn.className = "save-btn";
        saveBtn.textContent = "Save";

        postContent.replaceWith(textarea);
        target.replaceWith(saveBtn);

        saveBtn.addEventListener("click", () => {
            const newContent = textarea.value;
            const csrftoken = getCookie('csrftoken');
            fetch(`/edit_post/${postId}`, {
                method: "PUT",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrftoken
                },
                body: JSON.stringify({
                    content: newContent
                })
            })
            .then(res => {
                if (res.ok) {
                    postContent.textContent = newContent;
                    textarea.replaceWith(postContent);
                    saveBtn.replaceWith(target);
                } else {
                    alert("Something wrong with request");
                    return;
                }
            })
            .catch(e => {
                alert(e);
            })
        });

    });
});

likeBtns.forEach(btn => {
    btn.addEventListener("click", (e) => {
        const target = e.target;
        const postId = target.dataset.id;
        const postCard = target.closest(".card");
        const likesCount = postCard.querySelector(".post-likes span");
        
        const csrftoken = getCookie('csrftoken');
        fetch(`/handle_likes/${postId}`, {
            method: "POST", 
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": csrftoken
            }
        })
        .then(res => {
            if (res.ok) {
                return res.json();
            } else {
                alert("Something wrong with request");
                return;
            }
        })
        .then(data => {
            console.log(data)
            if (data.likes_count !== null || data.likes_count !== undefined) {
                likesCount.textContent = data.likes_count;
                if (data.liked === true) {
                    target.textContent = "Unlike";
                } else {
                    target.textContent = "Like";
                }
            }
        })
        .catch(e => {
            alert(e)
        });
    });
});